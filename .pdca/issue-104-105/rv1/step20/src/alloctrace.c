/* Step 20 (#104) -- LD_PRELOAD allocation interposer probe.
 * NOT production code. Intercepts the PLT allocation entry points
 * (malloc/calloc/realloc/free/memalign/aligned_alloc/posix_memalign/
 * valloc/pvalloc/strdup/strndup/reallocarray) for every shared library
 * in the process (executable, libuv loop thread AND libuv worker
 * threads, libc-as-caller, other libraries) and appends fixed-size
 * binary records to the file named by ALLOC_TRACE_PATH.
 * Records: kind 1=alloc 2=free 3=mark 4=module(header). Caller return
 * addresses come from backtrace() (up to 3 frames). Internal libc
 * allocations that never cross a PLT entry point are NOT observable
 * here (documented coverage gap). Reentrant recording is suppressed
 * with a thread-local guard; dropped records are counted and exported
 * via alloc_trace_dropped(). Host marks via alloc_trace_mark() set the
 * current iteration/stage (thread-local + atomic globals so worker
 * threads inherit the in-flight stage).
 */
#define _GNU_SOURCE
#include <execinfo.h>
#include <link.h>
#include <dlfcn.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <sched.h>
#include <sys/syscall.h>
#include <errno.h>

enum { K_ALLOC = 1, K_FREE = 2, K_MARK = 3, K_MODULE = 4 };
enum { F_MALLOC = 0, F_CALLOC = 1, F_REALLOC = 2, F_FREE = 3, F_MEMALIGN = 4,
       F_ALIGNED_ALLOC = 5, F_POSIX_MEMALIGN = 6, F_STRDUP = 7, F_STRNDUP = 8,
       F_REALLOCARRAY = 9, F_VALLOC = 10, F_PVALLOC = 11 };
enum { ST_NONE = 0, ST_PREP_ENTRY = 1, ST_INFLIGHT = 2, ST_CALLBACK = 3 };
enum { M_SNAPSHOT = 1, M_ITER_BEGIN = 2, M_SUBMIT_BEGIN = 3, M_SUBMIT_END = 4,
       M_RAMP_RETURN = 5, M_YIELD = 6, M_CALLBACK_BEGIN = 7,
       M_REQ_CLEANUP_BEGIN = 8, M_REQ_CLEANUP_END = 9, M_OUTCOME = 10,
       M_RESUME_BEGIN = 11, M_RESUME_END = 12, M_DESTROY_BEGIN = 13,
       M_DESTROY_END = 14, M_ITER_COMPLETE = 15, M_HOST_END = 16 };

typedef struct Rec {
  uint64_t seq; uint32_t kind; uint32_t func; uint64_t size; uint64_t ptr;
  uint64_t oldptr; uint64_t tid; int64_t iter; uint32_t stage; uint32_t mark;
  uint64_t a1; uint64_t a2; uint64_t caller0; uint64_t caller1; uint64_t caller2;
  char modname[32];
} Rec;
_Static_assert(sizeof(Rec) == 136, "record layout must stay 136 bytes");

static int g_fd = -1;
static uint64_t g_seq = 0;
static _Atomic int g_lock = 0;
static _Atomic int64_t g_iter = -1;
static _Atomic unsigned int g_stage = ST_NONE;
static _Atomic unsigned long long g_dropped_write = 0;
static _Atomic unsigned long long g_dropped_reentrant = 0;
static __thread int t_guard = 0;
static __thread int64_t t_iter = -1;
static __thread uint32_t t_stage = ST_NONE;
static long g_loop_tid = 0;

static void *(*real_malloc)(size_t);
static void *(*real_calloc)(size_t, size_t);
static void *(*real_realloc)(void *, size_t);
static void (*real_free)(void *);
static void *(*real_memalign)(size_t, size_t);
static void *(*real_aligned_alloc)(size_t, size_t);
static int (*real_posix_memalign)(void **, size_t, size_t);
static char *(*real_strdup)(const char *);
static char *(*real_strndup)(const char *, size_t);
static void *(*real_reallocarray)(void *, size_t, size_t);
static void *(*real_valloc)(size_t);
static void *(*real_pvalloc)(size_t);

static _Alignas(16) char boot_buf[16384];
static size_t boot_used = 0;
static int boot_is(const void *p) {
  return (const char *)p >= boot_buf && (const char *)p < boot_buf + sizeof(boot_buf);
}
static void *boot_alloc(size_t n) {
  size_t tot = (n + 15) & ~(size_t)15;
  if (tot < 16) tot = 16;
  if (boot_used + tot > sizeof(boot_buf)) return NULL;
  void *p = boot_buf + boot_used; boot_used += tot; return p;
}

static long my_tid(void) { return (long)syscall(SYS_gettid); }

static void emit_locked(Rec *r) {
  /* caller holds t_guard; serialized by spinlock so seq order == file order */
  while (atomic_exchange_explicit(&g_lock, 1, memory_order_acquire)) sched_yield();
  r->seq = g_seq++;
  if (g_fd < 0) {
    atomic_fetch_add_explicit(&g_dropped_write, 1, memory_order_relaxed);
  } else {
    const char *p = (const char *)r; size_t left = sizeof(*r);
    while (left > 0) {
      ssize_t w = write(g_fd, p, left);
      if (w <= 0) { atomic_fetch_add_explicit(&g_dropped_write, 1, memory_order_relaxed); break; }
      p += (size_t)w; left -= (size_t)w;
    }
  }
  atomic_store_explicit(&g_lock, 0, memory_order_release);
}

static void fill_common(Rec *r, uint32_t kind, uint32_t func) {
  memset(r, 0, sizeof(*r));
  r->kind = kind; r->func = func; r->tid = (uint64_t)my_tid();
  if (t_iter >= 0) { r->iter = t_iter; r->stage = t_stage; }
  else { r->iter = atomic_load_explicit(&g_iter, memory_order_relaxed);
         r->stage = atomic_load_explicit(&g_stage, memory_order_relaxed); }
}

__attribute__((noinline)) static void capture(Rec *r, int skip) {
  /* bt[0]=backtrace [1]=capture [2]=direct caller of capture.
   * caller0 is filled by the wrapper from __builtin_return_address(0)
   * (exact even for generated code without .eh_frame, where
   * backtrace() skips the ramp frame). skip points at caller1:
   * bt[skip] is the return address in the wrapper's caller when the
   * unwinder can walk it (system libraries carry .eh_frame). */
  void *bt[10];
  int n = backtrace(bt, 10);
  if (n > skip) r->caller1 = (uint64_t)(uintptr_t)bt[skip];
  if (n > skip + 1) r->caller2 = (uint64_t)(uintptr_t)bt[skip + 1];
}

__attribute__((noinline)) static void record_alloc(uint32_t func, uint64_t size,
                                                    void *ptr, void *oldptr, void *ra0) {
  if (t_guard) { atomic_fetch_add_explicit(&g_dropped_reentrant, 1, memory_order_relaxed); return; }
  t_guard = 1;
  Rec r; fill_common(&r, K_ALLOC, func); r.size = size;
  r.ptr = (uint64_t)(uintptr_t)ptr; r.oldptr = (uint64_t)(uintptr_t)oldptr;
  r.caller0 = (uint64_t)(uintptr_t)ra0;
  capture(&r, 5);  /* bt: 0 backtrace 1 capture 2 record_alloc 3 wrapper 4 caller(=caller0) 5 caller's caller */
  emit_locked(&r);
  t_guard = 0;
}

__attribute__((noinline)) static void record_free(void *ptr, void *ra0) {
  if (t_guard) { atomic_fetch_add_explicit(&g_dropped_reentrant, 1, memory_order_relaxed); return; }
  t_guard = 1;
  Rec r; fill_common(&r, K_FREE, F_FREE); r.ptr = (uint64_t)(uintptr_t)ptr;
  r.caller0 = (uint64_t)(uintptr_t)ra0;
  capture(&r, 5);
  emit_locked(&r);
  t_guard = 0;
}

static void *resolve_sym(const char *name) {
  int saved = t_guard; t_guard = 1;
  void *p = dlsym(RTLD_NEXT, name);
  t_guard = saved;
  return p;
}

static void ensure_resolved(void) {
  if (real_malloc) return;
  t_guard = 1;
  real_malloc = resolve_sym("malloc");
  real_calloc = resolve_sym("calloc");
  real_realloc = resolve_sym("realloc");
  real_free = resolve_sym("free");
  real_memalign = resolve_sym("memalign");
  real_aligned_alloc = resolve_sym("aligned_alloc");
  real_posix_memalign = resolve_sym("posix_memalign");
  real_strdup = resolve_sym("strdup");
  real_strndup = resolve_sym("strndup");
  real_reallocarray = resolve_sym("reallocarray");
  real_valloc = resolve_sym("valloc");
  real_pvalloc = resolve_sym("pvalloc");
  t_guard = 0;
}

/* ---- interposed entry points ---- */
__attribute__((noinline)) void *malloc(size_t size) {
  if (!real_malloc) { ensure_resolved(); if (!real_malloc) return boot_alloc(size); }
  void *p = real_malloc(size);
  record_alloc(F_MALLOC, size, p, NULL, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) void *calloc(size_t nmemb, size_t size) {
  if (!real_calloc) { if (real_malloc) ensure_resolved(); }
  if (!real_calloc) {
    size_t tot = nmemb * size; void *p = boot_alloc(tot);
    if (p) memset(p, 0, tot);
    return p;
  }
  void *p = real_calloc(nmemb, size);
  __uint128_t tot = (__uint128_t)nmemb * size;
  record_alloc(F_CALLOC, tot > UINT64_MAX ? UINT64_MAX : (uint64_t)tot, p, NULL, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) void *realloc(void *ptr, size_t size) {
  if (!real_realloc) ensure_resolved();
  if (boot_is(ptr)) {
    void *p = real_malloc(size);
    if (p && ptr && size) memcpy(p, ptr, size < 64 ? size : 64);
    record_alloc(F_REALLOC, size, p, ptr, __builtin_return_address(0));
    return p;
  }
  void *p = real_realloc(ptr, size);
  record_alloc(F_REALLOC, size, p, ptr, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) void *reallocarray(void *ptr, size_t nmemb, size_t size) {
  if (!real_reallocarray) ensure_resolved();
  if (boot_is(ptr)) {
    __uint128_t tot = (__uint128_t)nmemb * size;
    void *p = real_malloc(tot > SIZE_MAX ? SIZE_MAX : (size_t)tot);
    record_alloc(F_REALLOCARRAY, tot > UINT64_MAX ? UINT64_MAX : (uint64_t)tot, p, ptr, __builtin_return_address(0));
    return p;
  }
  void *p = real_reallocarray ? real_reallocarray(ptr, nmemb, size) : NULL;
  __uint128_t tot = (__uint128_t)nmemb * size;
  record_alloc(F_REALLOCARRAY, tot > UINT64_MAX ? UINT64_MAX : (uint64_t)tot, p, ptr, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) void free(void *ptr) {
  if (!ptr || boot_is(ptr)) return;
  if (!real_free) ensure_resolved();
  record_free(ptr, __builtin_return_address(0));
  real_free(ptr);
}
__attribute__((noinline)) void *memalign(size_t alignment, size_t size) {
  if (!real_memalign) ensure_resolved();
  void *p = real_memalign ? real_memalign(alignment, size) : NULL;
  record_alloc(F_MEMALIGN, size, p, NULL, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) void *aligned_alloc(size_t alignment, size_t size) {
  if (!real_aligned_alloc) ensure_resolved();
  void *p = real_aligned_alloc ? real_aligned_alloc(alignment, size) : NULL;
  record_alloc(F_ALIGNED_ALLOC, size, p, NULL, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) int posix_memalign(void **memptr, size_t alignment, size_t size) {
  if (!real_posix_memalign) ensure_resolved();
  int rc = real_posix_memalign ? real_posix_memalign(memptr, alignment, size) : ENOMEM;
  if (rc == 0 && *memptr) record_alloc(F_POSIX_MEMALIGN, size, *memptr, NULL, __builtin_return_address(0));
  return rc;
}
__attribute__((noinline)) void *valloc(size_t size) {
  if (!real_valloc) ensure_resolved();
  void *p = real_valloc ? real_valloc(size) : NULL;
  record_alloc(F_VALLOC, size, p, NULL, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) void *pvalloc(size_t size) {
  if (!real_pvalloc) ensure_resolved();
  void *p = real_pvalloc ? real_pvalloc(size) : NULL;
  record_alloc(F_PVALLOC, size, p, NULL, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) char *strdup(const char *s) {
  if (!real_strdup) ensure_resolved();
  char *p = real_strdup ? real_strdup(s) : NULL;
  record_alloc(F_STRDUP, p ? strlen(s) + 1 : 0, p, NULL, __builtin_return_address(0));
  return p;
}
__attribute__((noinline)) char *strndup(const char *s, size_t n) {
  if (!real_strndup) ensure_resolved();
  char *p = real_strndup ? real_strndup(s, n) : NULL;
  size_t len = 0; while (len < n && s[len]) ++len;
  record_alloc(F_STRNDUP, p ? len + 1 : 0, p, NULL, __builtin_return_address(0));
  return p;
}

/* ---- host marks API ---- */
__attribute__((visibility("default"), noinline))
void alloc_trace_mark(uint32_t code, uint64_t a1, uint64_t a2) {
  switch (code) {
    case M_ITER_BEGIN:
      t_iter = (int64_t)a1; t_stage = ST_PREP_ENTRY;
      atomic_store_explicit(&g_iter, t_iter, memory_order_relaxed);
      atomic_store_explicit(&g_stage, t_stage, memory_order_relaxed);
      break;
    case M_YIELD:
      t_stage = ST_INFLIGHT;
      atomic_store_explicit(&g_stage, t_stage, memory_order_relaxed);
      break;
    case M_CALLBACK_BEGIN:
      t_stage = ST_CALLBACK;
      atomic_store_explicit(&g_stage, t_stage, memory_order_relaxed);
      break;
    case M_ITER_COMPLETE:
      t_iter = (int64_t)a1;
      break;
    case M_HOST_END:
      t_stage = ST_NONE; t_iter = -1;
      atomic_store_explicit(&g_iter, -1, memory_order_relaxed);
      atomic_store_explicit(&g_stage, ST_NONE, memory_order_relaxed);
      break;
    default: break;
  }
  if (t_guard) return;
  t_guard = 1;
  Rec r; fill_common(&r, K_MARK, 0); r.mark = code; r.a1 = a1; r.a2 = a2;
  if (code == M_ITER_BEGIN || code == M_ITER_COMPLETE) r.iter = (int64_t)a1;
  r.caller0 = (uint64_t)(uintptr_t)__builtin_return_address(0);
  capture(&r, 4);  /* bt: 0 backtrace 1 capture 2 alloc_trace_mark 3 host caller(=caller0) 4 host's caller */
  emit_locked(&r);
  t_guard = 0;
  if (code == M_ITER_COMPLETE) { t_iter = -1; t_stage = ST_NONE;
    atomic_store_explicit(&g_iter, -1, memory_order_relaxed);
    atomic_store_explicit(&g_stage, ST_NONE, memory_order_relaxed); }
}

__attribute__((visibility("default")))
uint64_t alloc_trace_dropped(void) {
  return (uint64_t)atomic_load_explicit(&g_dropped_write, memory_order_relaxed)
       + (uint64_t)atomic_load_explicit(&g_dropped_reentrant, memory_order_relaxed)
       + (g_fd < 0 ? 1 : 0) * 1000000000ULL;
}
__attribute__((visibility("default")))
long alloc_trace_loop_tid(void) { return g_loop_tid; }

/* ---- module headers ---- */
static int module_cb(struct dl_phdr_info *info, size_t size, void *data) {
  (void)size; (void)data;
  Rec r; memset(&r, 0, sizeof(r));
  r.kind = K_MODULE; r.tid = (uint64_t)my_tid(); r.iter = -1;
  uint64_t base = (uint64_t)info->dlpi_addr; uint64_t end = base;
  for (int i = 0; i < info->dlpi_phnum; ++i) {
    const ElfW(Phdr) *ph = &info->dlpi_phdr[i];
    if (ph->p_type != PT_LOAD) continue;
    uint64_t e = base + ph->p_vaddr + ph->p_memsz;
    if (e > end) end = e;
  }
  r.a1 = base; r.a2 = end;
  const char *name = info->dlpi_name;
  const char *slash = strrchr(name, '/');
  const char *bn = slash ? slash + 1 : name;
  if (!*bn) bn = "(main)";
  size_t len = strlen(bn); if (len > 31) len = 31;
  memcpy(r.modname, bn, len);
  emit_locked(&r);
  return 0;
}

__attribute__((constructor)) static void trace_init(void) {
  g_loop_tid = my_tid();
  ensure_resolved();
  /* Warm the unwinder here (startup, before any measured window) so
   * its one-time internal allocations cannot occur mid-window. */
  { void *bt[4]; (void)backtrace(bt, 4); }
  const char *path = getenv("ALLOC_TRACE_PATH");
  if (path && *path) {
    g_fd = open(path, O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0644);
  }
  int saved = t_guard; t_guard = 1;
  if (g_fd >= 0) dl_iterate_phdr(module_cb, NULL);
  t_guard = saved;
}
