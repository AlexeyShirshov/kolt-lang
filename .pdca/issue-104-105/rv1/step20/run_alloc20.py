#!/usr/bin/env python3
"""Step 20 runner: separated allocation accounting, O0/direct/small only.

Rebuilds the accepted Step 17 O0 generated object from the accepted
post-lowering IR, builds host20 + the alloctrace LD_PRELOAD
interposer, runs warmup=20 + measured=100 real uv_fs_read iterations
through call_entry_direct_small, parses the binary allocation trace
and classifies every allocation/free event in each per-read window
into exactly one bucket: frame/request/buffer/adapter/libuv/
unattributed. Denominator: ITER_COMPLETE ok=1 with iteration>=warmup.
Exit 0 iff all checks pass in all requested runs."""
import collections, datetime, hashlib, json, os, re, struct, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step20"
STEP17 = WT + "/.pdca/issue-104-105/rv1/step17"
HOST_SRC = STEP + "/src/host20.cpp"
ALLOC_SRC = STEP + "/src/alloctrace.c"
GEN_SRC = STEP17 + "/src/gen17.cpp"
HOST17_SRC = STEP17 + "/src/host.cpp"
PRE = STEP17 + "/ir/pre-lowering.ll"
POST = STEP17 + "/ir/post-lowering.ll"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step20-boundary.md"
EXPECTED_HEAD = "931e353f53a6879b3202f5ff6c87d1bf0952717e"
EXPECTED_GEN = "8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"
EXPECTED_HOST17 = "bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"
EXPECTED_PRE = "a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a"
EXPECTED_POST = "8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551"
EXPECTED_PLAN = "450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f"
EXPECTED_O0_LL = "7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88"
EXPECTED_O0_OBJ = "f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0"
EXPECTED = b"libuv-host-step2-ok\n"
SEED = EXPECTED[0] - 41
WARMUP, MEASURED = 20, 100
HOME = os.path.expanduser("~")
L = HOME + "/.local/llvm-14/usr/lib/llvm-14"
BIN = L + "/bin"
LD = L + "/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"
REC_FMT = "<QIIQQQQqIIQQQQQ32s"
REC_SIZE = struct.calcsize(REC_FMT)
assert REC_SIZE == 136, REC_SIZE
MARK_NAMES = {1: "SNAPSHOT", 2: "ITER_BEGIN", 3: "SUBMIT_BEGIN", 4: "SUBMIT_END",
              5: "RAMP_RETURN", 6: "YIELD", 7: "CALLBACK_BEGIN",
              8: "REQ_CLEANUP_BEGIN", 9: "REQ_CLEANUP_END", 10: "OUTCOME",
              11: "RESUME_BEGIN", 12: "RESUME_END", 13: "DESTROY_BEGIN",
              14: "DESTROY_END", 15: "ITER_COMPLETE", 16: "HOST_END"}
EXPECTED_MARKS = ["ITER_BEGIN", "SUBMIT_BEGIN", "SUBMIT_END", "RAMP_RETURN", "YIELD",
                  "CALLBACK_BEGIN", "REQ_CLEANUP_BEGIN", "REQ_CLEANUP_END", "OUTCOME",
                  "RESUME_BEGIN", "RESUME_END", "DESTROY_BEGIN", "DESTROY_END", "ITER_COMPLETE"]
CATS = ["frame", "request", "buffer", "adapter", "libuv", "unattributed"]

def sha(p):
    try: return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def sz(p):
    try: return os.path.getsize(p)
    except FileNotFoundError: return -1

def run_cmd(argv, env_extra=None, drop_ld=False, timeout=180):
    env = dict(os.environ)
    if drop_ld: env.pop("LD_LIBRARY_PATH", None)
    if env_extra: env.update(env_extra)
    try:
        p = subprocess.run(argv, cwd=WT, capture_output=True, text=True, env=env, timeout=timeout)
        return p.returncode, p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        return -999, out, err, True

def parse_kv(text):
    kv = {}
    for ln in text.splitlines():
        m = re.match(r"^([A-Z0-9_]+)=(.*)$", ln.strip())
        if m: kv[m.group(1)] = m.group(2).strip()
    return kv
def iv(d, k, default=-999):
    try: return int(d.get(k, default))
    except (TypeError, ValueError): return default
def parse_nm_sizes(out):
    syms = {}
    for ln in out.splitlines():
        m = re.match(r"^([0-9a-f]+)\s+([0-9a-f]+)\s+([Tt])\s+(\S+)\s*$", ln.strip())
        if m: syms[m.group(4)] = (int(m.group(1), 16), int(m.group(2), 16))
        else:
            m2 = re.match(r"^([0-9a-f]+)\s+([Tt])\s+(\S+)\s*$", ln.strip())
            if m2: syms[m2.group(3)] = (int(m2.group(1), 16), -1)
    return syms

def parse_trace(path):
    data = open(path, "rb").read()
    recs, modules = [], []
    for off in range(0, len(data) - REC_SIZE + 1, REC_SIZE):
        (seq, kind, func, size, ptr, oldptr, tid, it, stage, mark, a1, a2,
         c0, c1, c2, mod) = struct.unpack_from(REC_FMT, data, off)
        r = {"seq": seq, "kind": kind, "func": func, "size": size, "ptr": ptr,
             "oldptr": oldptr, "tid": tid, "iter": it, "stage": stage,
             "mark": mark, "a1": a1, "a2": a2, "c0": c0, "c1": c1, "c2": c2,
             "modname": mod.split(b"\x00")[0].decode("utf-8", "replace")}
        recs.append(r)
        if kind == 4:
            modules.append({"name": r["modname"], "base": a1, "end": a2})
    return data, recs, modules

def module_of(addr, modules):
    for m in modules:
        if m["base"] <= addr < m["end"]:
            return (m["name"], addr - m["base"])
    return ("?", addr)

def sym_of(offset, syms_sorted):
    best = None
    for name, (addr, size) in syms_sorted:
        if addr <= offset and (size < 0 or offset < addr + size):
            return (name, True, offset - addr)
        if addr <= offset:
            best = (name, False, offset - addr)
    return best if best else ("?", False, offset)

def libuv_bufs_call_returns(objdump_text):
    """Return addresses following indirect call sites inside uv_fs_read."""
    addrs = []
    lines = objdump_text.splitlines()
    ins_addrs = []
    parsed = []
    for ln in lines:
        m = re.match(r"^\s+([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*\t?(.*)$", ln)
        if m:
            ins_addrs.append(int(m.group(1), 16))
            parsed.append((int(m.group(1), 16), m.group(2)))
    out = set()
    for i, (a, txt) in enumerate(parsed):
        if "call" in txt and ("*" in txt or "malloc" in txt) and i + 1 < len(parsed):
            out.add(parsed[i + 1][0])
    return out

def signed64(u):
    return u - (1 << 64) if u >= (1 << 63) else u

def analyze(trace_path, exe_syms, bufs_returns, loop_tid_hint, buffer_ptr=0):
    data, recs, modules = parse_trace(trace_path)
    syms_sorted = sorted(exe_syms.items(), key=lambda kv: kv[1][0])
    seqs = [r["seq"] for r in recs]
    seq_ok = all(seqs[i] < seqs[i + 1] for i in range(len(seqs) - 1))
    marks = [r for r in recs if r["kind"] == 3]
    by_iter_marks = collections.defaultdict(list)
    handles, markmap = {}, {}
    snapshots = []
    iter_ok = {}
    for r in marks:
        name = MARK_NAMES.get(r["mark"], "?")
        if name == "SNAPSHOT":
            snapshots.append(r); continue
        if name == "HOST_END": continue
        it = r["a1"] if name in ("ITER_BEGIN", "ITER_COMPLETE") else r["iter"]
        by_iter_marks[it].append((name, r))
        markmap.setdefault(it, {})[name] = [rr for nn, rr in by_iter_marks[it] if nn == name]
        if name == "RAMP_RETURN": handles[it] = r["a1"]
        if name == "ITER_COMPLETE": iter_ok[it] = (r["a2"] & 1) == 1
    loop_tid = loop_tid_hint
    exe_mods = [m["name"] for m in modules if m["name"].startswith("host") or m["name"] == "(main)"]
    # category classifier (single assignment, priority order documented)
    def classify(r):
        c0mod, c0off = module_of(r["c0"], modules)
        c1mod, c1off = module_of(r["c1"], modules)
        it = r["iter"]
        # caller1 (backtrace) is trusted only when caller0 sits in a
        # system library with .eh_frame; generated ramp frames have
        # none, so an exe caller0 makes caller1 meaningless.
        c1_trusted = c0mod not in exe_mods
        is_libuv = "libuv" in c0mod or (c1_trusted and "libuv" in c1mod)
        if c0mod != "?" and "alloctrace" in c0mod:
            return ("unattributed", f"instrumentation-caller-{c0mod}@{c0off:x}")
        if c0mod in exe_mods and r["ptr"] and handles.get(it) == r["ptr"]:
            sname, inrange, soff = sym_of(c0off, syms_sorted)
            if sname == "suspend_read_small" and inrange:
                return ("frame", f"ramp+{soff}")
        if "libuv" in c0mod and c0off in bufs_returns:
            return ("request", f"uv_fs_read_bufs_heap_copy@{c0off:x}")
        if buffer_ptr and r["ptr"] == buffer_ptr and c0mod in exe_mods:
            return ("buffer", "adapter-caller-ptr-eq-embedded-buffer")
        if is_libuv:
            who = "worker" if (loop_tid and r["tid"] != loop_tid) else "loop"
            return ("libuv", f"{who}-tid{r['tid']}-c0={c0mod}@{c0off:x}-c1={c1mod}@{c1off:x}")
        if c0mod in exe_mods:
            sname, inrange, soff = sym_of(c0off, syms_sorted)
            if sname == "suspend_read_small" and inrange:
                return ("unattributed", f"exe-ramp-other-ptr@{soff}")
            if sname.startswith("adapter_") or sname in ("start_iteration", "on_read",
                    "cleanup_read_req_once", "submit_close", "on_open", "on_close", "main"):
                return ("adapter", f"{sname}+{soff}")
            return ("unattributed", f"exe-{sname}+{soff}")
        return ("unattributed", f"{c0mod}@{c0off:x}-c1={c1mod}@{c1off:x}")
    # allocate categories in seq order; track ptr->cat for frees/realloc
    ptr_cat = {}
    classified = []  # (rec, cat, sublabel)
    for r in recs:
        if r["kind"] == 1:
            cat, sub = classify(r)
            classified.append((r, cat, sub))
            if r["oldptr"]:
                ptr_cat.pop(r["oldptr"], None)
            if r["ptr"]:
                ptr_cat[r["ptr"]] = cat
        elif r["kind"] == 2:
            cat = ptr_cat.pop(r["ptr"], "unattributed") if r["ptr"] else "unattributed"
            classified.append((r, cat, "free"))
    windows = {}
    for it, ms in by_iter_marks.items():
        names = [n for n, _ in ms]
        begin = next((r["seq"] for n, r in ms if n == "ITER_BEGIN"), None)
        end = next((r["seq"] for n, r in ms if n == "ITER_COMPLETE"), None)
        windows[it] = {"begin": begin, "end": end, "mark_names": names,
                       "marks": {n: r for n, r in ms}}
    def phase_of(it, seq):
        mm = windows.get(it, {}).get("marks", {})
        def s(name):
            r = mm.get(name); return r["seq"] if r else -1
        if seq < s("SUBMIT_BEGIN"): return "entry_pre_submit"
        if seq <= s("SUBMIT_END"): return "submit"
        if seq < s("CALLBACK_BEGIN"): return "inflight_wait"
        if seq <= s("REQ_CLEANUP_END"): return "req_cleanup"
        if seq <= s("RESUME_END"): return "resume"
        if seq <= s("DESTROY_END"): return "destroy"
        return "post_destroy"
    per_iter = {}
    for it, w in windows.items():
        if w["begin"] is None or w["end"] is None: continue
        agg = {}
        for r, cat, sub in classified:
            if w["begin"] < r["seq"] <= w["end"]:
                if r["iter"] != it:
                    agg.setdefault("ITER_MISMATCH", []).append(r["seq"])
                e = agg.setdefault(cat, {"alloc": 0, "bytes": 0, "free": 0, "subs": collections.Counter(), "phases": collections.Counter()})
                if r["kind"] == 1:
                    e["alloc"] += 1; e["bytes"] += r["size"]
                    e["subs"][sub] += 1; e["phases"][phase_of(it, r["seq"])] += 1
                else:
                    e["free"] += 1
        per_iter[it] = agg
    measured_iters = sorted(i for i in per_iter if i >= WARMUP and iter_ok.get(i))
    warmup_iters = sorted(i for i in per_iter if i < WARMUP and iter_ok.get(i))
    def totals(iters):
        tot = {c: {"alloc": 0, "bytes": 0, "free": 0} for c in CATS}
        subs = collections.Counter(); phases = collections.Counter()
        for i in iters:
            for c, e in per_iter[i].items():
                if c == "ITER_MISMATCH": continue
                tot[c]["alloc"] += e["alloc"]; tot[c]["bytes"] += e["bytes"]; tot[c]["free"] += e["free"]
                for k2, v2 in e["subs"].items(): subs[f"{c}:{k2}"] += v2
                for k2, v2 in e["phases"].items(): phases[f"{c}:{k2}"] += v2
        return tot, subs, phases
    mtot, msubs, mphases = totals(measured_iters)
    wtot, wsubs, wphases = totals(warmup_iters)
    spread = {}
    for c in CATS:
        counts = [per_iter[i].get(c, {"alloc": 0})["alloc"] for i in measured_iters]
        bytess = [per_iter[i].get(c, {"bytes": 0})["bytes"] for i in measured_iters]
        spread[c] = {"alloc_values": sorted(set(counts)), "bytes_values": sorted(set(bytess))}
    return {"trace_bytes": len(data), "records": len(recs), "seq_strict": seq_ok,
            "modules": modules, "windows": {i: {"marks": w["mark_names"], "ok": bool(iter_ok.get(i))}
                                            for i, w in windows.items()},
            "handles": handles, "snapshots": snapshots, "loop_tid": loop_tid,
            "measured_iters": measured_iters, "warmup_iters": warmup_iters,
            "measured_totals": mtot, "warmup_totals": wtot,
            "measured_subs": dict(msubs), "measured_phases": dict(mphases),
            "warmup_subs": dict(wsubs), "warmup_phases": dict(wphases),
            "spread": spread, "per_iter": {i: {c: {"alloc": e["alloc"], "bytes": e["bytes"], "free": e["free"]}
                                               for c, e in per_iter[i].items() if c != "ITER_MISMATCH"}
                                           for i in per_iter},
            "iter_mismatch_count": sum(len(per_iter[i].get("ITER_MISMATCH", [])) for i in per_iter),
            "all_records": recs, "classified": classified, "iter_ok": iter_ok,
            "markmap": markmap}

def one_run(run_id):
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    bdir = os.path.join(STEP, "build", f"run-{run_id}")
    os.makedirs(bdir, exist_ok=True); os.makedirs(os.path.join(STEP, "logs"), exist_ok=True)
    fixture = os.path.join(bdir, "input.txt")
    with open(fixture, "wb") as fh: fh.write(EXPECTED)
    checks = []
    def check(name, ok, detail=""): checks.append((name, bool(ok), detail))
    recs = []
    def rec(label, argv, env_extra=None, drop_ld=False, timeout=180):
        rc, o, e, to = run_cmd(argv, env_extra, drop_ld, timeout)
        recs.append((label, argv, rc, o, e, to)); return rc, o, e, to
    inputs = {p: sha(p) for p in (POST, PRE, GEN_SRC, HOST17_SRC, PLAN, HOST_SRC, ALLOC_SRC)}
    check("gen17_sha", inputs[GEN_SRC] == EXPECTED_GEN, inputs[GEN_SRC])
    check("host17_sha_preserved", inputs[HOST17_SRC] == EXPECTED_HOST17, inputs[HOST17_SRC])
    check("pre_sha", inputs[PRE] == EXPECTED_PRE, inputs[PRE])
    check("post_sha", inputs[POST] == EXPECTED_POST, inputs[POST])
    check("plan_sha", inputs[PLAN] == EXPECTED_PLAN, inputs[PLAN])
    check("fixture", len(EXPECTED) == 20 and (SEED + 41) % 256 == EXPECTED[0], f"seed={SEED}")
    rc_top, out_top, _, _ = rec("git top", ["git", "rev-parse", "--show-toplevel"], timeout=30)
    rc_head, out_head, _, _ = rec("git head", ["git", "rev-parse", "HEAD"], timeout=30)
    rc_br, out_br, _, _ = rec("git branch", ["git", "branch", "--show-current"], timeout=30)
    check("git_binding", rc_top == 0 and out_top.strip() == WT and rc_head == 0 and out_head.strip() == EXPECTED_HEAD and out_br.strip() == "experiment/104-105-native-async", f"{out_top.strip()} {out_head.strip()} {out_br.strip()}")
    ver = {}
    for nm in ("llvm-config", "opt", "llc"):
        rc, o, e, _ = rec(f"{nm} --version", [os.path.join(BIN, nm), "--version"], {"LD_LIBRARY_PATH": LD}, False, 60)
        ver[nm] = (rc, o.splitlines()[0] if o.strip() else e.strip())
        check(f"kit_{nm}_version_exit0", rc == 0 and "14.0.0" in ver[nm][1], ver[nm][1])
    for nm, argv in [("g++", ["g++", "--version"]), ("gcc", ["gcc", "--version"]), ("python3", ["python3", "--version"])]:
        rc, o, e, _ = rec(f"{nm} --version", argv, timeout=60)
        ver[nm] = (rc, (o or e).splitlines()[0] if (o or e).strip() else "")
        check(f"tool_{nm}_version_exit0", rc == 0, ver[nm][1])
    # ---- generated O0 object from accepted post-lowering ----
    irp = os.path.join(bdir, "o0.ll"); objp = os.path.join(bdir, "o0.o")
    rc, o, e, to = rec("opt o0", [os.path.join(BIN, "opt"), "-passes=default<O0>", "-S", POST, "-o", irp], {"LD_LIBRARY_PATH": LD})
    vrc, vo, ve, _ = rec("opt verify o0", [os.path.join(BIN, "opt"), "-passes=verify", "-S", irp, "-o", "/dev/null"], {"LD_LIBRARY_PATH": LD}, False, 60)
    check("o0_opt_exit0", rc == 0 and not to, f"exit={rc}")
    check("o0_ir_verify_exit0", vrc == 0, f"exit={vrc}")
    check("o0_ll_sha_step17_canonical", sha(irp) == EXPECTED_O0_LL, sha(irp))
    rc, o, e, to = rec("llc o0", [os.path.join(BIN, "llc"), "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-relocation-model=pic", "-O0", irp, "-o", objp], {"LD_LIBRARY_PATH": LD})
    check("o0_llc_exit0", rc == 0 and not to and sz(objp) > 0, f"exit={rc}")
    check("o0_obj_sha_step17_canonical", sha(objp) == EXPECTED_O0_OBJ, sha(objp))
    insp = {}
    for lbl, argv in [("nm_S", [os.path.join(BIN, "llvm-nm"), "-S", objp]),
                      ("nm_u", [os.path.join(BIN, "llvm-nm"), "-u", objp]),
                      ("objdump_dr", [os.path.join(BIN, "llvm-objdump"), "-dr", objp])]:
        rc2, o2, e2, _ = rec(f"obj inspect {lbl}", argv, {"LD_LIBRARY_PATH": LD}, False, 120)
        insp[lbl] = (rc2, o2, e2)
        check(f"obj_inspect_{lbl}_exit0", rc2 == 0, f"exit={rc2}")
    check("obj_undefined_needed", all(s in insp["nm_u"][1] for s in ("malloc", "free", "adapter_submit_read", "adapter_outcome_tag", "adapter_store_result_valid")), "")
    dsec = insp["objdump_dr"][1]
    mdir = re.search(r"<call_entry_direct_small>:(.*?)(?=\n[0-9a-f]+ <|\Z)", dsec, re.S)
    check("obj_direct_small_calls_ramp", bool(mdir) and "suspend_read_small" in mdir.group(1) and "callq *" not in mdir.group(1), (mdir.group(1)[:160].replace("\n", " | ") if mdir else "missing"))
    # ---- libuv static structure (system libuv.so.1) ----
    rc_ldd_pre, ldd_pre_out, _, _ = rec("ldd libuv path", ["ldd", "/lib/x86_64-linux-gnu/libuv.so.1"], timeout=60)
    libuv_path = os.path.realpath("/lib/x86_64-linux-gnu/libuv.so.1")
    check("libuv_file", os.path.exists(libuv_path), f"{libuv_path} sha256={sha(libuv_path)} size={sz(libuv_path)}")
    rc_uvdump, uvdump_out, _, _ = rec("objdump uv_fs_read", ["objdump", "-d", "--disassemble=uv_fs_read", libuv_path], timeout=120)
    check("libuv_uv_fs_read_disasm_exit0", rc_uvdump == 0, f"exit={rc_uvdump}")
    check("libuv_nbufs_le4_embedded_branch", "cmp" in uvdump_out and "$0x4,%r8d" in uvdump_out.replace(" ", ""), "")
    check("libuv_bufs_embedded_offset_0x178", "0x178(%rsi)" in uvdump_out, "")
    bufs_returns = libuv_bufs_call_returns(uvdump_out)
    check("libuv_bufs_heap_callsite_present_gt4", len(bufs_returns) >= 1, f"returns={[hex(x) for x in sorted(bufs_returns)]}")
    # ---- builds ----
    so = os.path.join(bdir, "alloctrace.so")
    argv_so = ["gcc", "-O2", "-g", "-fPIC", "-shared", "-fno-omit-frame-pointer", "-Wall", "-Wextra", "-Werror", ALLOC_SRC, "-o", so, "-ldl", "-lpthread"]
    rc, o, e, to = rec("build alloctrace.so", argv_so, timeout=180)
    check("alloctrace_build_exit0", rc == 0 and not to and sz(so) > 0, f"exit={rc} stderr={e[:200]}")
    exe = os.path.join(bdir, "host20")
    argv_exe = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror", HOST_SRC, objp, "-o", exe, "-luv"]
    rc, o, e, to = rec("build host20", argv_exe, timeout=180)
    check("host20_build_exit0", rc == 0 and not to and sz(exe) > 0, f"exit={rc} stderr={e[:200]}")
    check("host20_no_wrap_flags", "--wrap" not in " ".join(argv_exe), "")
    rc2, o2, e2, _ = rec("exe nm -g -S", [os.path.join(BIN, "llvm-nm"), "-g", "-S", "--defined-only", exe], {"LD_LIBRARY_PATH": LD}, False, 120)
    exe_syms = parse_nm_sizes(o2)
    check("exe_nm_exit0", rc2 == 0, f"exit={rc2}")
    for sym in ("suspend_read_small", "call_entry_direct_small", "adapter_submit_read", "adapter_coro_done", "adapter_resume_or_destroy"):
        check(f"exe_defines_{sym}", sym in exe_syms, sym)
    rc3, o3, e3, _ = rec("exe nm -u", [os.path.join(BIN, "llvm-nm"), "-u", exe], {"LD_LIBRARY_PATH": LD}, False, 120)
    check("exe_undefined_uv_fs_read", "uv_fs_read" in o3, "")
    check("exe_no_wrap_malloc", "__wrap_malloc" not in o3 and "__wrap_malloc" not in exe_syms, "")
    rc4, o4, e4, _ = rec("ldd exe", ["ldd", exe], timeout=60)
    check("exe_links_libuv_so", "libuv.so" in o4, o4.replace("\n", " ")[:200])
    # ---- run ----
    trace = os.path.join(bdir, "trace.bin")
    if os.path.exists(trace): os.remove(trace)
    env_run = {"LD_PRELOAD": so, "ALLOC_TRACE_PATH": trace}
    argv_run = [exe, fixture, str(SEED), str(WARMUP), str(MEASURED)]
    rc, out, err, to = rec("host20 run", argv_run, env_run, True, 180)
    kv = parse_kv(out)
    check("host_exit0", rc == 0 and not to, f"exit={rc} timeout={to} stderr={err[:200]}")
    check("host_result_ok", kv.get("RESULT") == "OK" and kv.get("MODE") == "generated_coroutine_separated_read_allocations", repr({k: kv.get(k) for k in ("RESULT", "MODE")}))
    check("host_counts", kv.get("SUCCESSFUL_WARMUP_READS") == str(WARMUP) and kv.get("SUCCESSFUL_MEASURED_READS") == str(MEASURED) and kv.get("ITERATIONS_COMPLETED") == str(WARMUP + MEASURED) and kv.get("LOOP_OK") == "1" and kv.get("READS_OK") == "1", "")
    check("host_trace_present", kv.get("TRACE_PRESENT") == "1", kv.get("TRACE_DROPPED", ""))
    # HOST_START structural tokens
    hs = {}
    mhs = re.search(r"^HOST_START (.*)$", out, re.M)
    if mhs:
        for tok in mhs.group(1).split():
            if "=" in tok:
                k, v = tok.split("=", 1); hs[k] = v
    check("host_structural_sizes", iv(hs, "uv_fs_t_sizeof", 0) > 0 and iv(hs, "uv_buf_t_sizeof", 0) > 0 and iv(hs, "buffer_capacity", 0) == 64 and iv(hs, "read_nbufs", 0) == 1, repr(hs))
    check("host_structural_offsets_distinct", len({hs.get("read_req_offset"), hs.get("buffer_offset"), hs.get("buf_offset"), hs.get("open_req_offset"), hs.get("close_req_offset")}) == 5, repr({k: hs.get(k) for k in ("read_req_offset", "buffer_offset", "buf_offset", "open_req_offset", "close_req_offset")}))
    check("host_trace_file_nonempty", sz(trace) > 0 and sz(trace) % REC_SIZE == 0, f"size={sz(trace)}")
    analysis = None
    if sz(trace) > 0 and sz(trace) % REC_SIZE == 0:
        loop_tid = iv(hs, "loop_owner_tid", 0)
        try:
            buffer_ptr = int(hs.get("op_ptr", "0"), 16) + int(hs.get("buffer_offset", "0"))
        except ValueError:
            buffer_ptr = 0
        analysis = analyze(trace, exe_syms, bufs_returns, loop_tid, buffer_ptr)
        A = analysis
        check("trace_seq_strictly_increasing", A["seq_strict"], f"records={A['records']}")
        modnames = [m["name"] for m in A["modules"]]
        check("trace_modules_include_libuv_libc_exe_preload",
              any("libuv" in n for n in modnames) and any("libc" in n for n in modnames) and any("alloctrace" in n for n in modnames) and any(n.startswith("host") or n == "(main)" for n in modnames),
              repr(modnames))
        check("trace_snapshot_once_at_warmup", len(A["snapshots"]) == 1 and A["snapshots"][0]["a1"] == WARMUP, repr([s["a1"] for s in A["snapshots"]]))
        check("trace_windows_all_iters", sorted(A["windows"].keys()) == list(range(WARMUP + MEASURED)), f"n={len(A['windows'])}")
        check("trace_mark_sequence_each_window", all(w["marks"] == EXPECTED_MARKS for w in A["windows"].values()), "")
        check("trace_submit_rc0_all", all(signed64(A["markmap"][i]["SUBMIT_END"][0]["a2"]) == 0 for i in A["windows"]), "")
        check("trace_callback_result20_all", all(signed64(A["markmap"][i]["CALLBACK_BEGIN"][0]["a2"]) == 20 for i in A["windows"]), "")
        check("trace_ramp_pending_all", all(A["markmap"][i]["RAMP_RETURN"][0]["a2"] == 0 and A["handles"].get(i, 0) != 0 for i in A["windows"]), "")
        check("trace_resume_done_all", all(A["markmap"][i]["RESUME_END"][0]["a2"] == 1 for i in A["windows"]), "")
        check("trace_outcome_tag1_count20_all", all(((A["markmap"][i]["OUTCOME"][0]["a2"] >> 32) & 0xffffffff) == 1 and (A["markmap"][i]["OUTCOME"][0]["a2"] & 0xffffffff) == 20 for i in A["windows"]), "")
        check("trace_iter_ok_all", all(A["iter_ok"].values()) and len(A["iter_ok"]) == WARMUP + MEASURED, "")
        check("denominator_trace_eq_host", len(A["measured_iters"]) == MEASURED and len(A["measured_iters"]) == iv(kv, "SUCCESSFUL_MEASURED_READS"), f"trace={len(A['measured_iters'])}")
        check("trace_no_iter_mismatch", A["iter_mismatch_count"] == 0, f"mismatch={A['iter_mismatch_count']}")
        mt = A["measured_totals"]; wt = A["warmup_totals"]
        for scope, tot, nit in (("measured", mt, MEASURED), ("warmup", wt, WARMUP)):
            check(f"{scope}_frame_1x40_per_read", tot["frame"]["alloc"] == nit and tot["frame"]["bytes"] == 40 * nit and tot["frame"]["free"] == nit, repr(tot["frame"]))
        check("measured_total_partition_alloc", sum(mt[c]["alloc"] for c in CATS) == sum(e["alloc"] for i in A["measured_iters"] for e in A["per_iter"][i].values()), "")
        check("measured_total_partition_bytes", sum(mt[c]["bytes"] for c in CATS) == sum(e["bytes"] for i in A["measured_iters"] for e in A["per_iter"][i].values()), "")
        # raw recount of alloc events inside measured windows (independent of classifier)
        beginseq = {}; endseq = {}
        for r in A["all_records"]:
            if r["kind"] == 3 and MARK_NAMES.get(r["mark"]) == "ITER_BEGIN": beginseq[r["a1"]] = r["seq"]
            if r["kind"] == 3 and MARK_NAMES.get(r["mark"]) == "ITER_COMPLETE": endseq[r["a1"]] = r["seq"]
        raw_alloc = sum(1 for r, c, s in A["classified"] if r["kind"] == 1 and any(beginseq[i] < r["seq"] <= endseq[i] for i in A["measured_iters"]))
        raw_bytes = sum(r["size"] for r, c, s in A["classified"] if r["kind"] == 1 and any(beginseq[i] < r["seq"] <= endseq[i] for i in A["measured_iters"]))
        check("measured_partition_vs_raw_events", sum(mt[c]["alloc"] for c in CATS) == raw_alloc and sum(mt[c]["bytes"] for c in CATS) == raw_bytes, f"raw_alloc={raw_alloc} raw_bytes={raw_bytes}")
        for c in CATS:
            if c in ("frame",): continue
            vals = A["spread"][c]
            check(f"measured_spread_{c}_recorded", len(vals["alloc_values"]) >= 1, repr(vals))
        frame_spread = A["spread"]["frame"]
        check("measured_frame_spread_degenerate", frame_spread["alloc_values"] == [1] and frame_spread["bytes_values"] == [40], repr(frame_spread))
        dropped = iv(kv, "TRACE_DROPPED", -1)
        snap_dropped = A["snapshots"][0]["a2"] if A["snapshots"] else -1
        host_end = [r for r in A["all_records"] if r["kind"] == 3 and r["mark"] == 16]
        end_dropped = host_end[0]["a2"] if host_end else -1
        check("trace_dropped_zero_after_snapshot", snap_dropped == end_dropped == dropped,
              f"at_snapshot={snap_dropped} at_host_end={end_dropped} summary={dropped} (pre-snapshot drops are startup/warmup coverage, excluded by the snapshot boundary)")
        # worker-thread observation: any alloc/free on non-loop tid in windows?
        worker_tids = sorted({r["tid"] for r, c, s in A["classified"] if r["tid"] != loop_tid and any(beginseq[i] < r["seq"] <= endseq[i] for i in A["measured_iters"])})
        check("worker_tids_inside_measured_recorded", True, f"worker_tids={worker_tids} loop_tid={loop_tid}")
        summary = {"run": run_id, "denominator": len(A["measured_iters"]),
                   "measured_totals": mt, "warmup_totals": wt,
                   "measured_subs": A["measured_subs"], "measured_phases": A["measured_phases"],
                   "warmup_subs": A["warmup_subs"], "spread": A["spread"],
                   "records": A["records"], "trace_bytes": A["trace_bytes"],
                   "worker_tids_measured": worker_tids, "loop_tid": loop_tid,
                   "host_kv": {k: kv.get(k) for k in ("LIBUV_VERSION", "SEED")}}
        with open(os.path.join(bdir, "analysis.json"), "w") as fh:
            json.dump(summary, fh, indent=2, sort_keys=True)
    else:
        check("trace_analysis_available", False, "trace missing or bad size")
        analysis = None
    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    result = "PASS" if not failed else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(STEP, "logs", f"run-step20-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 20 run {run_id}: separated allocation accounting O0/direct/small (LD_PRELOAD interposer)\n")
        fh.write(f"run_id=step20-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"treatment=O0 opt -passes=default<O0> + llc -O0 on accepted Step 17 post-lowering; host20 direct/small only (static Op, marks-only tracing in window); alloctrace.so LD_PRELOAD interposes PLT malloc/calloc/realloc/free/memalign/aligned_alloc/posix_memalign/valloc/pvalloc/strdup/strndup/reallocarray process-wide (exe+libuv loop+libuv workers)\n")
        fh.write(f"boundary=per-read ITER_BEGIN..ITER_COMPLETE marks (preparation incl. buffer reset/uv_buf_init, entry/ramp, submit, in-flight wait incl. worker threads, callback: req cleanup, outcome, resume, destroy); uv_fs_open before first iteration and uv_fs_close after last are OUTSIDE the per-read boundary (once per process); warmup excluded by SNAPSHOT/iteration>=20 denominator\n")
        fh.write(f"classification=exactly one bucket per event by priority: frame(ramp caller+ptr==handle) > request(uv_fs_read bufs heap-copy callsite) > buffer(adapter caller+ptr==embedded buffer) > libuv(caller/libuv-next-frame, loop/worker sublabel) > adapter(exe adapter/host caller) > unattributed(other/instrumentation/libc-internal). Frees inherit the category of the allocation that produced the pointer; realloc removes oldptr mapping. Request/buffer embeddability is structural: static Op + nbufs=1 embedded branch in uv_fs_read disassembly.\n")
        fh.write(f"worktree={WT} LD_LIBRARY_PATH_for_llvm_tools={LD}\n")
        fh.write("input_sha256:\n")
        for p, d in inputs.items(): fh.write(f"  {p} sha256={d}\n")
        fh.write(f"fixture={fixture} len={len(EXPECTED)} sha256={sha(fixture)} hex={EXPECTED.hex()} seed={SEED} warmup={WARMUP} measured={MEASURED}\n")
        fh.write(f"versions={ver!r}\n")
        fh.write(f"libuv_path={libuv_path} sha256={sha(libuv_path)} size={sz(libuv_path)} bufs_heap_return_offsets={[hex(x) for x in sorted(bufs_returns)]}\n")
        fh.write(f"obj={objp} sha256={sha(objp)} size={sz(objp)} ir={irp} sha256={sha(irp)} size={sz(irp)}\n")
        fh.write(f"alloctrace_so={so} sha256={sha(so)} size={sz(so)} argv={argv_so!r}\n")
        fh.write(f"host20_exe={exe} sha256={sha(exe)} size={sz(exe)} argv={argv_exe!r}\n")
        fh.write(f"host_run_argv={argv_run!r} env_LD_PRELOAD={so} env_ALLOC_TRACE_PATH={trace} host_exit={rc}\n")
        fh.write(f"host_start={hs!r}\n")
        if analysis:
            A = analysis
            fh.write("\n## measured totals (iteration>=warmup, ok=1)\n")
            for c in CATS:
                e = A["measured_totals"][c]
                fh.write(f"MEASURED category={c} alloc={e['alloc']} bytes={e['bytes']} free={e['free']} per_read_alloc_Q6={(e['alloc']*1000000)//MEASURED if MEASURED else -1} per_read_bytes_Q6={(e['bytes']*1000000)//MEASURED if MEASURED else -1}\n")
            fh.write("\n## warmup totals (iteration<warmup, ok=1, context only)\n")
            for c in CATS:
                e = A["warmup_totals"][c]
                fh.write(f"WARMUP category={c} alloc={e['alloc']} bytes={e['bytes']} free={e['free']}\n")
            fh.write("\n## measured sublabels (top 40)\n")
            for k, v in sorted(A["measured_subs"].items(), key=lambda kv: -kv[1])[:40]:
                fh.write(f"MEASURED_SUB {k} count={v}\n")
            fh.write("\n## measured phase split\n")
            for k, v in sorted(A["measured_phases"].items()):
                fh.write(f"MEASURED_PHASE {k} count={v}\n")
            fh.write("\n## spread per iteration (measured)\n")
            for c in CATS:
                fh.write(f"SPREAD category={c} {A['spread'][c]!r}\n")
            fh.write(f"trace_records={A['records']} trace_bytes={A['trace_bytes']} modules={A['modules']!r}\n")
        fh.write("\nchecks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)} checks_failed={len(failed)}\n")
        fh.write("--- command records ---\n")
        for label, argv, rc2, o, e, to in recs:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc2} timeout={to}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nRESULT={result}\n")
    print(f"run-{run_id}: checks={passed}/{len(checks)} RESULT={result} log={log}")
    if analysis:
        mt = analysis["measured_totals"]
        for c in CATS:
            e = mt[c]
            print(f"  {c:13s} alloc={e['alloc']}/{MEASURED} bytes={e['bytes']}/{MEASURED} free={e['free']}")
    else:
        print("  analysis=MISSING")
    return result == "PASS"

def main():
    ids = sys.argv[1:] or ["001", "002", "003"]
    ok = True
    for rid in ids:
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
