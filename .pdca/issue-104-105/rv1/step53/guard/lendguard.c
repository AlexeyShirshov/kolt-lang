/* Step 46 lend guard support (isolated prototype runtime support, not the
 * Kolt kernel): token table for scoped lend / lend mutable over one stable
 * unmanaged buffer. Generated IR calls lend_check_read/lend_check_write
 * before every readU32/writeU32; a failed check returns 0 and the generated
 * code branches to its deny return BEFORE dereferencing the buffer.
 * Single-threaded scenario only: no locking, no concurrent-ABA claim.
 * Tokens are issued sequentially and never reused within a process. */
#include <stdio.h>

#define LEND_MAX_TOKENS 128
#define LEND_MODE_SHARED 1
#define LEND_MODE_MUTABLE 2

struct lend_token {
    long buf;
    int len;
    int mode;
    int active;
};

static struct lend_token tokens[LEND_MAX_TOKENS];
static int issued = 0;

static const char *mode_name(int mode) {
    return mode == LEND_MODE_MUTABLE ? "mutable" : "shared";
}

static struct lend_token *find_token(int token) {
    if (token < 1 || token > issued) return 0;
    return &tokens[token - 1];
}

static int acquire(long buf, int len, int mode) {
    int i;
    for (i = 0; i < issued; i++) {
        if (!tokens[i].active || tokens[i].buf != buf) continue;
        if (mode == LEND_MODE_MUTABLE) {
            fprintf(stderr, "LEND_DENY_ACQUIRE mode=mutable buf=0x%lx len=%d reason=borrow-active\n", buf, len);
            fflush(stderr);
            return 0;
        }
        if (tokens[i].mode == LEND_MODE_MUTABLE) {
            fprintf(stderr, "LEND_DENY_ACQUIRE mode=shared buf=0x%lx len=%d reason=mutable-active\n", buf, len);
            fflush(stderr);
            return 0;
        }
    }
    if (issued >= LEND_MAX_TOKENS) {
        fprintf(stderr, "LEND_DENY_ACQUIRE mode=%s buf=0x%lx len=%d reason=table-full\n", mode_name(mode), buf, len);
        fflush(stderr);
        return 0;
    }
    issued++;
    tokens[issued - 1].buf = buf;
    tokens[issued - 1].len = len;
    tokens[issued - 1].mode = mode;
    tokens[issued - 1].active = 1;
    fprintf(stderr, "LEND_OPEN mode=%s buf=0x%lx token=%d len=%d\n", mode_name(mode), buf, issued, len);
    fflush(stderr);
    return issued;
}

int lend_acquire_shared(long buf, int len) { return acquire(buf, len, LEND_MODE_SHARED); }
int lend_acquire_mutable(long buf, int len) { return acquire(buf, len, LEND_MODE_MUTABLE); }

int lend_release(int token) {
    struct lend_token *t = find_token(token);
    if (!t || !t->active) {
        fprintf(stderr, "LEND_DENY_RELEASE token=%d reason=not-active-token\n", token);
        fflush(stderr);
        return 0;
    }
    t->active = 0;
    fprintf(stderr, "LEND_CLOSE mode=%s buf=0x%lx token=%d\n", mode_name(t->mode), t->buf, token);
    fflush(stderr);
    return 1;
}

int lend_check_read(int token, long buf) {
    struct lend_token *t = find_token(token);
    if (!t || !t->active) {
        fprintf(stderr, "LEND_DENY_READ buf=0x%lx token=%d reason=not-active-token\n", buf, token);
        fflush(stderr);
        return 0;
    }
    if (t->buf != buf) {
        fprintf(stderr, "LEND_DENY_READ buf=0x%lx token=%d reason=buf-mismatch\n", buf, token);
        fflush(stderr);
        return 0;
    }
    return 1;
}

int lend_check_write(int token, long buf) {
    struct lend_token *t = find_token(token);
    if (!t || !t->active) {
        fprintf(stderr, "LEND_DENY_WRITE buf=0x%lx token=%d reason=not-active-token\n", buf, token);
        fflush(stderr);
        return 0;
    }
    if (t->buf != buf) {
        fprintf(stderr, "LEND_DENY_WRITE buf=0x%lx token=%d reason=buf-mismatch\n", buf, token);
        fflush(stderr);
        return 0;
    }
    if (t->mode != LEND_MODE_MUTABLE) {
        fprintf(stderr, "LEND_DENY_WRITE buf=0x%lx token=%d reason=shared-token\n", buf, token);
        fflush(stderr);
        return 0;
    }
    return 1;
}
