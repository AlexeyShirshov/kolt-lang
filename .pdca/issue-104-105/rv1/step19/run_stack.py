#!/usr/bin/env python3
"""Step 19 runner: native-stack entry/resume/destroy on the accepted
8-cell matrix (O0/O2 x direct/runtime-indirect x small/large).

Treatment: opt -passes=default<O0|O2> + llc -O0|-O2 on the common
accepted Step 17 post-lowering module; objects must be byte-identical
to Step 17 canonical run-001. Host (step19/src/host.cpp) identical
g++ -O2 -mno-red-zone both variants, linked -Wl,--wrap,malloc
-Wl,--wrap,free, no -luv: synchronous main-thread hook completion
after yield acknowledgement, no file, no uv_fs_read. Dynamic probe:
RSP baseline immediately before each phase call in main; named host
functions sample RSP as first statement while a phase flag is active.
Static analysis: frame allocations and rsp-relative accesses parsed
from THIS executable's objdump, chained per covered phase path;
unknown downstream segments (libc malloc/free) are reported as
unknown, never as zero. seed=63 warmup=500 measured=2000 confirmed
iterations per cell. Exit 0 iff every check in all 3 runs passes."""
import datetime, hashlib, math, os, re, struct, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step19"
STEP17 = WT + "/.pdca/issue-104-105/rv1/step17"
STEP18 = WT + "/.pdca/issue-104-105/rv1/step18"
HOST_SRC = STEP + "/src/host.cpp"
POST = STEP17 + "/ir/post-lowering.ll"
PRE = STEP17 + "/ir/pre-lowering.ll"
GEN17 = STEP17 + "/src/gen17.cpp"
HOST17 = STEP17 + "/src/host.cpp"
HOST18 = STEP18 + "/src/host.cpp"
HOST15 = WT + "/.pdca/issue-104-105/rv1/step15/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step19-boundary.md"
EXPECTED_HEAD = "0cac535ee3db86f8ab8969e720f68cd8e31b8f04"
EXPECTED_HOST = "42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721"
EXPECTED_POST = "8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551"
EXPECTED_PRE = "a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a"
EXPECTED_GEN17 = "8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"
EXPECTED_HOST17 = "bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"
EXPECTED_HOST18 = "8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9"
EXPECTED_HOST15 = "d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
EXPECTED_PLAN = "b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8"
EXPECTED_OBJ = {"o0": "f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
                "o2": "63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925"}
EXPECTED_IR = {"o0": "7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
               "o2": "6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b"}
HOOK_PAYLOAD = b"hook-step19-ok\n"
SEED = HOOK_PAYLOAD[0] - 41  # 63
WARMUP, MEASURED = 500, 2000
HOME = os.path.expanduser("~")
L = HOME + "/.local/llvm-14/usr/lib/llvm-14"
BIN = L + "/bin"
LD = L + "/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"
TARGETS = ("small", "large")
MODES = ("direct", "indirect")
FRAMES = {"small": (40, 8), "large": (72, 8)}
SAMPLED_HOST = ["__wrap_malloc", "__wrap_free", "adapter_submit_read",
                "adapter_live_word", "adapter_live_checksum",
                "adapter_outcome_tag", "adapter_outcome_count",
                "adapter_copied_first_byte", "adapter_store_result_valid",
                "adapter_cleanup_request_once", "adapter_publish_submit_rejected"]
LEAF_HOST = ["adapter_submit_read", "adapter_live_word", "adapter_live_checksum",
             "adapter_outcome_tag", "adapter_outcome_count",
             "adapter_copied_first_byte", "adapter_store_result_valid",
             "adapter_cleanup_request_once", "adapter_publish_submit_rejected",
             "adapter_coro_done"]
EXPECTED_A = {
    "o0": {"call_entry_direct_small": 8, "call_entry_direct_large": 8,
           "call_entry_indirect": 24, "suspend_read_small": 56,
           "suspend_read_large": 56, "suspend_read_small.resume": 40,
           "suspend_read_large.resume": 88, "suspend_read_small.destroy": 40,
           "suspend_read_large.destroy": 88, "adapter_resume_or_destroy": 8,
           "adapter_coro_done": 0, "__wrap_malloc": 0, "__wrap_free": 0},
    "o2": {"call_entry_direct_small": 8, "call_entry_direct_large": 8,
           "call_entry_indirect": 8, "suspend_read_small": 40,
           "suspend_read_large": 40, "suspend_read_small.resume": 40,
           "suspend_read_large.resume": 104, "suspend_read_small.destroy": 0,
           "suspend_read_large.destroy": 0, "adapter_resume_or_destroy": 0,
           "adapter_coro_done": 0, "__wrap_malloc": 0, "__wrap_free": 0},
}
for _d in EXPECTED_A.values():
    for _f in SAMPLED_HOST:
        _d[_f] = 0

def sha(p):
    try: return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def sz(p):
    try: return os.path.getsize(p)
    except FileNotFoundError: return -1
def run_cmd(argv, env_ld=False, timeout=300):
    env = dict(os.environ)
    if env_ld: env["LD_LIBRARY_PATH"] = LD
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
def parse_tokens(ln):
    d = {}
    for t in ln.split():
        if "=" in t:
            k, v = t.split("=", 1); d[k] = v
    return d
def iv(d, k, default=-999):
    try: return int(d.get(k, default))
    except (TypeError, ValueError): return default
def pv(d, k):
    try: return int(str(d.get(k, "")), 16)
    except (TypeError, ValueError): return -1
def quantile(sorted_data, q):
    if not sorted_data: return -1
    pos = q * (len(sorted_data) - 1)
    lo = math.floor(pos); hi = math.ceil(pos)
    if lo == hi: return float(sorted_data[int(pos)])
    return float(sorted_data[lo] * (hi - pos) + sorted_data[hi] * (pos - lo))
def stats(vals):
    s = sorted(vals); n = len(s)
    mean = sum(s) / n if n else -1
    var = (sum((x - mean) ** 2 for x in s) / (n - 1)) if n > 1 else 0.0
    return {"n": n, "min": s[0] if s else -1, "p10": quantile(s, 0.10),
            "median": quantile(s, 0.5), "p90": quantile(s, 0.90),
            "p99": quantile(s, 0.99), "max": s[-1] if s else -1,
            "mean": mean, "stdev": math.sqrt(var)}
def fmt_stats(st):
    return (f"n={st['n']} min={st['min']} p10={st['p10']:.1f} median={st['median']:.1f} "
            f"p90={st['p90']:.1f} p99={st['p99']:.1f} max={st['max']} mean={st['mean']:.1f} stdev={st['stdev']:.1f}")
def function_bodies(lines):
    bodies = {}; cur = None; buf = []
    for ln in lines:
        if ln.startswith("define "):
            if cur is not None: bodies[cur] = buf
            m = re.search(r"@([\w.$-]+)\(", ln)
            cur = m.group(1) if m else "?"; buf = [ln]
        elif cur is not None:
            if ln.startswith("}"):
                buf.append(ln); bodies[cur] = buf; cur = None; buf = []
            else: buf.append(ln)
    if cur is not None: bodies[cur] = buf
    return bodies
def split_top(s):
    out = []; depth = 0; cur = ""
    for ch in s:
        if ch == "(":
            depth += 1; cur += ch
        elif ch == ")":
            depth -= 1; cur += ch
        elif ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return out
def frame_layout(ir_text, tname):
    m = re.search(r"%suspend_read_" + tname + r"\.Frame = type \{([^}]*)\}", ir_text)
    if not m: return (-1, -1, [])
    elems = split_top(m.group(1))
    off = 0; align = 1
    for e in elems:
        mi = re.match(r"^i(\d+)$", e)
        if mi:
            bits = int(mi.group(1)); s = a = max(1, bits // 8)
        elif e.endswith("*"):
            s = a = 8
        else:
            s = a = 8
        align = max(align, a)
        off = (off + a - 1) // a * a + s
    size = (off + align - 1) // align * align
    return (size, align, elems)
def malloc_size_in_body(body):
    defs = {}
    for ln in body:
        m = re.search(r"(%[\w.$-]+)\s*=\s*(.*)$", ln.strip())
        if m: defs[m.group(1)] = m.group(2)
    for ln in body:
        m = re.search(r"@malloc\(i64 ([^)]+)\)", ln)
        if m and "call" in ln and not ln.strip().startswith("declare"):
            a = m.group(1).strip()
            if a in defs:
                mz = re.search(r"zext i32 (\d+)", defs[a])
                if mz: return int(mz.group(1)), a
                return defs[a], a
            try: return int(a), a
            except ValueError: return a, a
    return None, None
def parse_nm_sizes(out):
    syms = {}
    for ln in out.splitlines():
        m = re.match(r"^([0-9a-f]+)\s+([0-9a-f]+)\s+([Tt])\s+(\S+)\s*$", ln.strip())
        if m: syms[m.group(4)] = (int(m.group(1), 16), int(m.group(2), 16))
        else:
            m2 = re.match(r"^([0-9a-f]+)\s+([Tt])\s+(\S+)\s*$", ln.strip())
            if m2: syms[m2.group(3)] = (int(m2.group(1), 16), -1)
    return syms
def objdump_sections(text):
    secs = {}; cur = None; buf = []
    for ln in text.splitlines():
        m = re.match(r"^[0-9a-f]+ <([^>]+)>:\s*$", ln.strip())
        if m:
            if cur is not None: secs[cur] = buf
            cur = m.group(1); buf = [ln]
        elif cur is not None:
            buf.append(ln)
    if cur is not None: secs[cur] = buf
    return secs
def elf_text(path):
    try: data = open(path, "rb").read()
    except FileNotFoundError: return (-1, "MISSING", {})
    if len(data) < 64 or data[:4] != b"\x7fELF": return (-1, "NOTELF", {})
    is64 = data[4] == 2; endian = "<" if data[5] == 1 else ">"
    if is64:
        e_shoff = struct.unpack_from(endian + "Q", data, 0x28)[0]
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from(endian + "HHH", data, 0x3A)
    else:
        e_shoff = struct.unpack_from(endian + "I", data, 0x20)[0]
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from(endian + "HHH", data, 0x2E)
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        if is64:
            name, _typ, _flags, _addr, offset, size = struct.unpack_from(endian + "IIQQQQ", data, off)
        else:
            name, _typ, _flags, _addr, offset, size = struct.unpack_from(endian + "IIIIII", data, off)
        secs.append((name, offset, size))
    str_off, str_size = secs[e_shstrndx][1], secs[e_shstrndx][2]
    strtab = data[str_off:str_off + str_size]
    out = {}
    for name_idx, offset, size in secs:
        end = strtab.find(b"\x00", name_idx)
        nm = strtab[name_idx:end].decode("utf-8", "replace")
        out[nm] = (offset, size)
    if ".text" not in out: return (-1, "NOTEXT", out)
    off, size = out[".text"]
    return (size, hashlib.sha256(data[off:off + size]).hexdigest(), out)
def target_set(t):
    base = "suspend_read_" + t
    return [base, base + ".resume", base + ".destroy", base + ".cleanup"]
INSTR_RE = re.compile(r"^\s*[0-9a-f]+:\s+(?:[0-9a-f]{2} )+\s*([a-z][a-z0-9.]*)\s*(.*?)\s*$")
def parse_instrs(lines):
    out = []
    for ln in lines:
        m = INSTR_RE.match(ln)
        if m: out.append((m.group(1), m.group(2), ln))
    return out
def frame_alloc(lines):
    """Rsp decrease from function entry to the first call/unconditional
    jmp/ret in layout order (prologue + any rsp-only prefix); also the
    cumulative allocation at the first 'movq %rsp,%r8' sample, if any."""
    alloc = 0; sample_alloc = None
    for mn, ops, _ln in parse_instrs(lines):
        if sample_alloc is None and mn == "movq" and re.match(r"^%rsp,%r\d+$", ops.replace(" ", "")):
            sample_alloc = alloc
        if mn == "pushq": alloc += 8
        elif mn == "popq": alloc -= 8
        elif mn in ("subq", "addq") and "%rsp" in ops:
            mm = re.search(r"\$(-?\d+)", ops)
            if mm:
                imm = int(mm.group(1))
                alloc += imm if mn == "subq" else -imm
        if mn in ("callq", "jmpq", "retq", "jmp"):
            break
    return alloc, sample_alloc
def call_targets(lines):
    tg = []
    for ln in lines:
        if "callq" in ln or re.search(r"\bjmp[q]?\s", ln):
            m = re.search(r"<([^>]+)>", ln)
            if m:
                name = m.group(1).split("+")[0].split("@")[0]
                tg.append(name)
    return tg
def min_rsp_disp(lines):
    vals = []
    for ln in lines:
        for mm in re.finditer(r"(-?\d+)\(%rsp\)", ln):
            vals.append(int(mm.group(1)))
    return min(vals) if vals else None
def static_chain(vname, mode, t, A):
    caller = A["call_entry_direct_" + t] if mode == "direct" else A["call_entry_indirect"]
    ramp = A["suspend_read_" + t]
    entry = 8 + caller + 8 + ramp + 8
    helper_extra = 0 if vname == "o2" else (8 + A["adapter_resume_or_destroy"])
    resume = 8 + helper_extra + A["suspend_read_" + t + ".resume"] + 8
    destroy = 8 + helper_extra + A["suspend_read_" + t + ".destroy"] + (0 if vname == "o2" else 8)
    return {"entry": entry, "resume": resume, "destroy": destroy,
            "terms": f"entry=8(host-ret)+{caller}(caller-frame)+8(caller->ramp)+{ramp}(ramp-frame)+8(ramp->callee); "
                     f"resume=8(host-ret)+{helper_extra}(helper call-ret+frame or tail-jmp 0)+{A['suspend_read_'+t+'.resume']}(resume-frame)+8(resume->adapter); "
                     f"destroy=8(host-ret)+{helper_extra}(helper)+{A['suspend_read_'+t+'.destroy']}(destroy-frame)+{0 if vname=='o2' else 8}(destroy->free call-ret or tail-jmp 0)"}

def one_run(run_id):
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    bdir = os.path.join(STEP, "build", f"run-{run_id}")
    os.makedirs(bdir, exist_ok=True); os.makedirs(os.path.join(STEP, "logs"), exist_ok=True)
    checks = []
    def check(name, ok, detail=""): checks.append((name, bool(ok), detail))
    recs = []
    def rec(label, argv, env_ld=False, timeout=300):
        rc, o, e, to = run_cmd(argv, env_ld, timeout)
        recs.append((label, argv, rc, o, e, to)); return rc, o, e, to
    inputs = {p: sha(p) for p in (POST, PRE, GEN17, HOST17, HOST18, HOST15, HOST_SRC, PLAN)}
    check("host19_sha", inputs[HOST_SRC] == EXPECTED_HOST, inputs[HOST_SRC])
    check("post17_sha", inputs[POST] == EXPECTED_POST, inputs[POST])
    check("pre17_sha", inputs[PRE] == EXPECTED_PRE, inputs[PRE])
    check("gen17_preserved_sha", inputs[GEN17] == EXPECTED_GEN17, inputs[GEN17])
    check("host17_preserved_sha", inputs[HOST17] == EXPECTED_HOST17, inputs[HOST17])
    check("host18_preserved_sha", inputs[HOST18] == EXPECTED_HOST18, inputs[HOST18])
    check("host15_preserved_sha", inputs[HOST15] == EXPECTED_HOST15, inputs[HOST15])
    check("plan_sha", inputs[PLAN] == EXPECTED_PLAN, inputs[PLAN])
    check("hook_seed_binding", len(HOOK_PAYLOAD) == 15 and HOOK_PAYLOAD[0] == 104 and (SEED + 41) % 256 == 104, f"seed={SEED} payload={HOOK_PAYLOAD!r}")
    rc_top, out_top, _, _ = rec("git top", ["git", "rev-parse", "--show-toplevel"], timeout=30)
    rc_head, out_head, _, _ = rec("git head", ["git", "rev-parse", "HEAD"], timeout=30)
    rc_br, out_br, _, _ = rec("git branch", ["git", "branch", "--show-current"], timeout=30)
    check("git_binding", rc_top == 0 and out_top.strip() == WT and rc_head == 0 and out_head.strip() == EXPECTED_HEAD and out_br.strip() == "experiment/104-105-native-async", f"{out_top.strip()} {out_head.strip()} {out_br.strip()}")
    ver = {}
    for nm in ("llvm-config", "opt", "llc"):
        rc, o, e, _ = rec(f"{nm} --version", [os.path.join(BIN, nm), "--version"], True, 60)
        ver[nm] = (rc, o.splitlines()[0] if o.strip() else e.strip())
        check(f"kit_{nm}_version_exit0", rc == 0 and "14.0.0" in ver[nm][1], ver[nm][1])
    rc_un, out_un, _, _ = rec("uname", ["uname", "-a"], timeout=30)
    try: cpu = [ln for ln in open("/proc/cpuinfo") if ln.startswith("model name")][0].strip()
    except Exception: cpu = "CPUINFO_MISSING"
    try: load0 = open("/proc/loadavg").read().strip()
    except Exception: load0 = "LOADAVG_MISSING"
    check("conditions_recorded", rc_un == 0 and "x86_64" in out_un, out_un.strip()[:160])
    # ---- pre/post IR structure (accepted Step 17 input) ----
    pre_text = open(PRE).read() if os.path.exists(PRE) else ""
    pre_bodies = function_bodies(pre_text.splitlines())
    post_text = open(POST).read() if os.path.exists(POST) else ""
    post_bodies = function_bodies(post_text.splitlines())
    for t in TARGETS:
        body = pre_bodies.get("suspend_read_" + t, [])
        joined = "\n".join(body)
        check(f"pre_{t}_has_coro_suspend", "@llvm.coro.suspend" in joined, "")
        if t == "large":
            words = [ln for ln in body if "@adapter_live_word(" in ln]
            first_suspend = next((i for i, ln in enumerate(body) if "@llvm.coro.suspend" in ln), -1)
            first_word = next((i for i, ln in enumerate(body) if "@adapter_live_word(" in ln), -1)
            check("pre_large_8_live_words_before_suspend", len(words) == 8 and 0 <= first_word < first_suspend, f"words={len(words)}")
        else:
            check("pre_small_no_live_calls", "@adapter_live_word(" not in joined and "@adapter_live_checksum(" not in joined, "")
    ind = "\n".join(pre_bodies.get("call_entry_indirect", []))
    check("pre_indirect_caller_indirect_call", re.search(r"call i8\* %\w+\(i32", ind) is not None and "@suspend_read_" not in ind, "")
    for t in TARGETS:
        sz_, al_, elems = frame_layout(post_text, t)
        check(f"post_frame_{t}_layout", (sz_, al_) == FRAMES[t], f"size={sz_} align={al_}")
        check(f"post_{t}_outlined", all(("suspend_read_" + t + s) in post_bodies for s in (".resume", ".destroy")), "")
    # ---- variants: opt + llc identical to Step 17 canonical ----
    variants = {}
    for vname, passes in [("o0", "default<O0>"), ("o2", "default<O2>")]:
        irp = os.path.join(bdir, f"{vname}.ll")
        rc, o, e, to = rec(f"opt {vname}", [os.path.join(BIN, "opt"), f"-passes={passes}", "-S", POST, "-o", irp], True)
        vrc, vo, ve, _ = rec(f"opt verify {vname}", [os.path.join(BIN, "opt"), "-passes=verify", "-S", irp, "-o", "/dev/null"], True, 60)
        irtext = open(irp).read() if os.path.exists(irp) else ""
        bodies = function_bodies(irtext.splitlines())
        v = {"ir": irp, "opt_exit": rc, "verify_exit": vrc, "bytes": len(irtext.encode()), "sha256": sha(irp), "llc_level": "-O0" if vname == "o0" else "-O2", "bodies": bodies, "text": irtext}
        variants[vname] = v
        check(f"{vname}_opt_exit0", rc == 0 and not to, f"exit={rc}")
        check(f"{vname}_ir_verify_exit0", vrc == 0, f"exit={vrc}")
        check(f"{vname}_ir_identical_step17_run001", v["sha256"] == EXPECTED_IR[vname], v["sha256"])
        coro_defs = [n for n in bodies if n.startswith("suspend_read_")]
        check(f"{vname}_ir_both_targets_outlined", all(("suspend_read_" + t + ".resume") in bodies and ("suspend_read_" + t + ".destroy") in bodies for t in TARGETS), repr(sorted(coro_defs)))
        for t in TARGETS:
            sz_, al_, elems = frame_layout(irtext, t)
            ms, raw = malloc_size_in_body(bodies.get("suspend_read_" + t, []))
            v[f"frame_{t}"] = (sz_, al_); v[f"malloc_{t}"] = (ms, raw)
            check(f"{vname}_frame_{t}_layout_same", (sz_, al_) == FRAMES[t], f"size={sz_} align={al_}")
            check(f"{vname}_malloc_{t}_retained_expected", ms == FRAMES[t][0], f"malloc={ms} raw={raw}")
        indb = "\n".join(bodies.get("call_entry_indirect", []))
        check(f"{vname}_ir_indirect_call_preserved", re.search(r"call i8\* %", indb) is not None and "@suspend_read_" not in indb, "")
        check(f"{vname}_ir_direct_calls_preserved", "@suspend_read_small(" in "\n".join(bodies.get("call_entry_direct_small", [])) and "@suspend_read_large(" in "\n".join(bodies.get("call_entry_direct_large", [])), "")
    for vname in ("o0", "o2"):
        v = variants[vname]
        objp = os.path.join(bdir, f"{vname}.o")
        rc, o, e, to = rec(f"llc {vname}", [os.path.join(BIN, "llc"), "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-relocation-model=pic", v["llc_level"], v["ir"], "-o", objp], True)
        v["obj"] = objp; v["llc_exit"] = rc
        check(f"{vname}_llc_exit0", rc == 0 and not to and sz(objp) > 0, f"exit={rc}")
        check(f"{vname}_obj_identical_step17_canonical", sha(objp) == EXPECTED_OBJ[vname], sha(objp))
        insp = {}
        for lbl, argv in [("nm_S", [os.path.join(BIN, "llvm-nm"), "-S", objp]),
                          ("nm_u", [os.path.join(BIN, "llvm-nm"), "-u", objp]),
                          ("objdump_dr", [os.path.join(BIN, "llvm-objdump"), "-dr", objp]),
                          ("readobj_sections", [os.path.join(BIN, "llvm-readobj"), "--sections", objp])]:
            rc2, o2, e2, _ = rec(f"{vname} inspect {lbl}", argv, True, 120)
            insp[lbl] = (rc2, o2, e2)
            check(f"{vname}_inspect_{lbl}_exit0", rc2 == 0, f"exit={rc2}")
        v["insp"] = insp
        nm_s = parse_nm_sizes(insp["nm_S"][1]); v["syms"] = nm_s
        secs = objdump_sections(insp["objdump_dr"][1]); v["disasm"] = secs
        text_size, text_sha, sects = elf_text(objp)
        v["obj_sha"] = sha(objp); v["obj_size"] = sz(objp); v["text_size"] = text_size; v["text_sha"] = text_sha
        check(f"{vname}_obj_text_parsed", text_size > 0, f"text={text_size}")
        undef_syms = [ln.split()[-1].split("@")[0] for ln in insp["nm_u"][1].splitlines() if ln.strip()]
        v["undef_syms"] = undef_syms
        check(f"{vname}_obj_undefined_adapter_malloc_free", all(s in insp["nm_u"][1] for s in ("malloc", "free", "adapter_submit_read", "adapter_live_checksum", "adapter_live_word")), "")
        check(f"{vname}_obj_no_libuv_undefined", not any(s.startswith("uv_") for s in undef_syms), repr([s for s in undef_syms if s.startswith("uv_")]))
        for t in TARGETS:
            dsec = "\n".join(secs.get("call_entry_direct_" + t, []))
            check(f"{vname}_asm_direct_{t}_callq_ramp", re.search(r"callq\s", dsec) is not None and "callq *" not in dsec and ("R_X86_64_PLT32\t" in dsec) and (f"suspend_read_{t}" in dsec), dsec.replace("\n", " | ")[:220])
        isec = "\n".join(secs.get("call_entry_indirect", []))
        check(f"{vname}_asm_indirect_callq_star", re.search(r"callq\s+\*", isec) is not None and "R_X86_64_PLT32" not in isec and "suspend_read_" not in isec, isec.replace("\n", " | ")[:220])
    # ---- host builds (with --wrap + -mno-red-zone) ----
    for vname in ("o0", "o2"):
        v = variants[vname]
        exe = os.path.join(bdir, f"host-{vname}")
        argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror", "-mno-red-zone", HOST_SRC, v["obj"], "-Wl,--wrap,malloc", "-Wl,--wrap,free", "-o", exe]
        rc, o, e, to = rec(f"build host {vname}", argv, timeout=180)
        v["exe"] = exe; v["exe_sha"] = sha(exe); v["exe_size"] = sz(exe); v["build_argv"] = argv; v["build_exit"] = rc
        check(f"{vname}_host_build_exit0", rc == 0 and not to and sz(exe) > 0, f"exit={rc} err={e[:200]}")
        rc2, o2, e2, _ = rec(f"exe nm {vname}", [os.path.join(BIN, "llvm-nm"), "-g", "-S", "--defined-only", exe], True, 120)
        v["exe_syms"] = parse_nm_sizes(o2); v["exe_nm_exit"] = rc2
        check(f"{vname}_exe_nm_exit0", rc2 == 0, f"exit={rc2}")
        for sym in ("suspend_read_small", "suspend_read_large", "call_entry_direct_small", "call_entry_direct_large", "call_entry_indirect", "adapter_coro_done", "adapter_resume_or_destroy", "__wrap_malloc", "__wrap_free"):
            check(f"{vname}_exe_defines_{sym}", sym in v["exe_syms"], sym)
        rc3, o3, e3, _ = rec(f"exe nm undef {vname}", [os.path.join(BIN, "llvm-nm"), "-u", exe], True, 120)
        undef_exe = [ln.split()[-1].split("@")[0] for ln in o3.splitlines() if ln.strip()]
        v["exe_undef_syms"] = undef_exe
        check(f"{vname}_exe_nm_undef_exit0", rc3 == 0, f"exit={rc3}")
        check(f"{vname}_exe_no_libuv_undefined", not any(s.startswith("uv_") for s in undef_exe), repr([s for s in undef_exe if s.startswith("uv_")]))
        check(f"{vname}_exe_malloc_free_undefined_via_real", "malloc" in undef_exe and "free" in undef_exe, repr([s for s in undef_exe if s in ("malloc", "free")]))
        # executable disassembly + static frame analysis bound to THIS exe
        rc4, o4, e4, _ = rec(f"exe objdump -d {vname}", [os.path.join(BIN, "llvm-objdump"), "-d", exe], True, 180)
        v["exe_objdump_exit"] = rc4
        check(f"{vname}_exe_objdump_exit0", rc4 == 0, f"exit={rc4}")
        esecs = objdump_sections(o4); v["exe_secs"] = esecs
        A = {}; sampleA = {}; mindisp = {}; targets = {}
        relevant = list(EXPECTED_A[vname].keys()) + SAMPLED_HOST
        for fn in relevant:
            lines = esecs.get(fn, [])
            a, sa = frame_alloc(lines) if lines else (-999, None)
            A[fn] = a; sampleA[fn] = sa; mindisp[fn] = min_rsp_disp(lines); targets[fn] = call_targets(lines)
            if fn in EXPECTED_A[vname]:
                check(f"{vname}_static_frame_{fn}", fn in esecs and a == EXPECTED_A[vname][fn], f"A={a} expected={EXPECTED_A[vname][fn]}")
        v["A"] = A; v["sampleA"] = sampleA; v["mindisp"] = mindisp; v["targets"] = targets
        for fn in SAMPLED_HOST:
            check(f"{vname}_sample_at_entry_{fn}", sampleA.get(fn) == 0, f"sample_alloc={sampleA.get(fn)}")
        for fn in relevant:
            check(f"{vname}_no_below_rsp_{fn}", mindisp.get(fn) is None or mindisp[fn] >= 0, f"min_rsp_disp={mindisp.get(fn)}")
            joined = "\n".join(esecs.get(fn, []))
            if fn.startswith("suspend_read_") or fn.startswith("call_entry") or fn in ("adapter_resume_or_destroy", "adapter_coro_done"):
                check(f"{vname}_no_rsp_rbp_frame_{fn}", "%rsp, %rbp" not in joined, "")
        for fn in LEAF_HOST:
            joined = "\n".join(esecs.get(fn, []))
            check(f"{vname}_leaf_no_call_{fn}", "callq" not in joined, "")
        for fn in ("__wrap_malloc", "__wrap_free"):
            joined = "\n".join(esecs.get(fn, []))
            check(f"{vname}_wrap_tailjmp_{fn}", "callq" not in joined and re.search(r"\bjmp\s+0x[0-9a-f]+ <\.plt", joined) is not None, joined.replace("\n", " | ")[:200])
        for t in TARGETS:
            ramp_lines = esecs.get("suspend_read_" + t, [])
            check(f"{vname}_exe_ramp_{t}_calls_wrap_malloc", "__wrap_malloc" in targets.get("suspend_read_" + t, []), repr(targets.get("suspend_read_" + t)))
            check(f"{vname}_exe_ramp_{t}_calls_submit", "adapter_submit_read" in targets.get("suspend_read_" + t, []), "")
            if t == "large":
                check(f"{vname}_exe_ramp_large_calls_live_word_x8", targets.get("suspend_read_large", []).count("adapter_live_word") == 8, repr(targets.get("suspend_read_large")))
            dsec = "\n".join(esecs.get("call_entry_direct_" + t, []))
            check(f"{vname}_exe_direct_{t}_calls_ramp", f"suspend_read_{t}" in targets.get("call_entry_direct_" + t, []) and "callq *" not in dsec, repr(targets.get("call_entry_direct_" + t)))
            rtargets = targets.get("suspend_read_" + t + ".resume", [])
            check(f"{vname}_exe_resume_{t}_adapter_calls", all(x in rtargets for x in ("adapter_outcome_tag", "adapter_outcome_count", "adapter_copied_first_byte", "adapter_store_result_valid")), repr(rtargets))
            if t == "large":
                check(f"{vname}_exe_resume_large_checksum", "adapter_live_checksum" in rtargets, repr(rtargets))
            dtargets = targets.get("suspend_read_" + t + ".destroy", [])
            check(f"{vname}_exe_destroy_{t}_to_wrap_free", "__wrap_free" in dtargets, repr(dtargets))
            # tail vs call shape for destroy-free and helper
            dj = "\n".join(esecs.get("suspend_read_" + t + ".destroy", []))
            if vname == "o2":
                check(f"{vname}_exe_destroy_{t}_tailjmp_free", re.search(r"\bjmp\s+0x[0-9a-f]+ <__wrap_free>", dj) is not None, "")
            else:
                check(f"{vname}_exe_destroy_{t}_call_free", re.search(r"callq\s+0x[0-9a-f]+ <__wrap_free>", dj) is not None, "")
        isec = "\n".join(esecs.get("call_entry_indirect", []))
        check(f"{vname}_exe_indirect_entry_callq_star", re.search(r"callq\s+\*", isec) is not None and isec.count("callq") == 1 and "suspend_read_" not in isec, isec.replace("\n", " | ")[:220])
        hsec = "\n".join(esecs.get("adapter_resume_or_destroy", []))
        if vname == "o0":
            check(f"{vname}_exe_helper_call_frame_slots", "callq\t*(%rax)" in hsec and "callq\t*8(%rax)" in hsec, hsec.replace("\n", " | ")[:220])
        else:
            check(f"{vname}_exe_helper_tailjmp_table", "jmpq\t*(%rdi,%rsi,8)" in hsec, hsec.replace("\n", " | ")[:220])
        check(f"{vname}_exe_cleanup_presence_recorded", ("suspend_read_small.cleanup" in esecs) == (vname == "o0"), f"small_cleanup={'suspend_read_small.cleanup' in esecs} large_cleanup={'suspend_read_large.cleanup' in esecs}")
        v["static"] = {(mode, t): static_chain(vname, mode, t, A) for mode in MODES for t in TARGETS}
    check("host_build_argv_identical_except_obj_exe",
          [x.replace(variants["o0"]["obj"], "OBJ").replace(variants["o0"]["exe"], "EXE") for x in variants["o0"]["build_argv"]] ==
          [x.replace(variants["o2"]["obj"], "OBJ").replace(variants["o2"]["exe"], "EXE") for x in variants["o2"]["build_argv"]], "")
    check("host_build_wrap_no_redzone_no_luv", "-mno-red-zone" in variants["o0"]["build_argv"] and "-Wl,--wrap,malloc" in variants["o0"]["build_argv"] and "-Wl,--wrap,free" in variants["o0"]["build_argv"] and "-luv" not in variants["o0"]["build_argv"], repr(variants["o0"]["build_argv"]))
    # ---- 8 stack executions ----
    cells = []
    for vname in ("o0", "o2"):
        v = variants[vname]
        for mode in MODES:
            for t in TARGETS:
                stc = v["static"][(mode, t)]
                argv = [v["exe"], str(SEED), str(WARMUP), str(MEASURED), mode, t]
                rc, out, err, to = rec(f"host run {vname} {mode} {t}", argv, timeout=300)
                kv = parse_kv(out)
                stack = [parse_tokens(ln) for ln in out.splitlines() if ln.startswith("STACK ")]
                hstart_line = next((ln for ln in out.splitlines() if ln.startswith("HOST_START ")), "")
                hstart = parse_tokens(hstart_line)
                meas = [d for d in stack if d.get("phase") == "measured"]
                warm = [d for d in stack if d.get("phase") == "warmup"]
                st_entry = stats([iv(d, "entry_depth") for d in meas])
                st_resume = stats([iv(d, "resume_depth") for d in meas])
                st_destroy = stats([iv(d, "destroy_depth") for d in meas])
                cells.append({"variant": vname, "mode": mode, "target": t, "argv": argv, "exit": rc,
                              "kv": kv, "stack": stack, "hstart": hstart, "static": stc,
                              "st_entry": st_entry, "st_resume": st_resume, "st_destroy": st_destroy})
                P = f"cell_{vname}_{mode}_{t}"
                def cc(name, ok, detail=""): check(f"{P}_{name}", ok, detail)
                cc("run_exit0", rc == 0 and not to, f"exit={rc} timeout={to}")
                cc("result_mode_target", kv.get("RESULT") == "OK" and kv.get("MODE") == "stack_generated_coroutine_hook_pairs" and kv.get("ENTRY_MODE") == mode and kv.get("SELECTED_TARGET") == t, repr({k: kv.get(k) for k in ("RESULT", "ENTRY_MODE", "SELECTED_TARGET")}))
                ramp_ptr = hstart.get("suspend_read_" + t + "_ptr", "")
                cc("host_start_selection", hstart.get("entry_mode") == mode and hstart.get("selected_target") == t and hstart.get("selected_fn_ptr") == ramp_ptr and ramp_ptr not in ("", None) and hstart.get("submit_path") == "HOOK_NO_LIBUV" and hstart.get("no_file") == "1" and hstart.get("probe") == "FIXED_POINTS_RSP_SAMPLER" and hstart.get("host_no_red_zone") == "1", f"ramp={ramp_ptr} sel={hstart.get('selected_fn_ptr')}")
                total_iters = WARMUP + MEASURED
                cc("stack_counts", len(stack) == total_iters and len(warm) == WARMUP and len(meas) == MEASURED and len(set(iv(d, "iteration") for d in stack)) == total_iters, f"stack={len(stack)} warm={len(warm)} meas={len(meas)}")
                cc("stack_all_ok_confirmed", all(d.get("ok") == "1" and d.get("points_ok") == "1" and d.get("done_before") == "0" and d.get("done_after") == "1" and d.get("result_valid") == "1" and d.get("resume_count") == "1" and d.get("destroy_count") == "1" and d.get("submit_source") == "3" and d.get("selected_fn_ptr") == ramp_ptr for d in stack), "")
                cc("depths_equal_static_all_iters", all(iv(d, "entry_depth") == stc["entry"] and iv(d, "resume_depth") == stc["resume"] and iv(d, "destroy_depth") == stc["destroy"] for d in stack), f"static={stc['entry']}/{stc['resume']}/{stc['destroy']}")
                def baseline_ok(d):
                    b1 = pv(d, "entry_baseline_sp"); b2 = pv(d, "resume_baseline_sp"); b3 = pv(d, "destroy_baseline_sp")
                    return b1 > 0 and b1 == b2 == b3 and pv(d, "entry_min_sample_sp") == b1 - iv(d, "entry_depth") and pv(d, "resume_min_sample_sp") == b2 - iv(d, "resume_depth") and pv(d, "destroy_min_sample_sp") == b3 - iv(d, "destroy_depth")
                cc("baselines_same_thread_equal_and_min_sp_arithmetic", all(baseline_ok(d) for d in stack) and len(set(pv(d, "entry_baseline_sp") for d in stack)) == 1, f"distinct_baselines={len(set(pv(d, 'entry_baseline_sp') for d in stack))}")
                if t == "large":
                    cc("live_calls_per_iteration", all(iv(d, "live_word_calls") == 8 and iv(d, "live_checksum_calls") == 1 for d in stack), "")
                else:
                    cc("no_live_calls", all(iv(d, "live_word_calls") == 0 and iv(d, "live_checksum_calls") == 0 for d in stack), "")
                exp_live_word = 8 * total_iters if t == "large" else 0
                exp_live_sum = total_iters if t == "large" else 0
                exp_samples_entry = (10 if t == "large" else 2) * total_iters
                exp_samples_resume = (5 if t == "large" else 4) * total_iters
                point_expect = {"POINT_COUNT_MALLOC_WRAP": total_iters, "POINT_COUNT_FREE_WRAP": total_iters,
                                "POINT_COUNT_SUBMIT": total_iters, "POINT_COUNT_LIVE_WORD": exp_live_word,
                                "POINT_COUNT_LIVE_CHECKSUM": exp_live_sum, "POINT_COUNT_TAG": total_iters,
                                "POINT_COUNT_COUNT": total_iters, "POINT_COUNT_FIRST": total_iters,
                                "POINT_COUNT_STORE": total_iters, "POINT_COUNT_CLEANUP_ONCE": 0,
                                "POINT_COUNT_PUBLISH_REJECTED": 0}
                point_max_expect = {"POINT_MAX_DEPTH_MALLOC_WRAP": stc["entry"], "POINT_MAX_DEPTH_FREE_WRAP": stc["destroy"],
                                    "POINT_MAX_DEPTH_SUBMIT": stc["entry"], "POINT_MAX_DEPTH_LIVE_WORD": stc["entry"] if t == "large" else 0,
                                    "POINT_MAX_DEPTH_LIVE_CHECKSUM": stc["resume"] if t == "large" else 0, "POINT_MAX_DEPTH_TAG": stc["resume"],
                                    "POINT_MAX_DEPTH_COUNT": stc["resume"], "POINT_MAX_DEPTH_FIRST": stc["resume"],
                                    "POINT_MAX_DEPTH_STORE": stc["resume"]}
                cc("summary_counts", kv.get("SUCCESSFUL_WARMUP") == str(WARMUP) and kv.get("SUCCESSFUL_MEASURED") == str(MEASURED) and kv.get("CONFIRMED_PAIRS_MEASURED") == str(MEASURED) and kv.get("ITERATIONS_COMPLETED") == str(total_iters) and kv.get("HOOK_SUBMIT_TOTAL") == str(total_iters) and kv.get("HOOK_PUBLISH_TOTAL") == str(total_iters) and kv.get("LIBUV_CALLED_TOTAL") == "0" and kv.get("READ_CALLBACK_TOTAL") == "0" and kv.get("RESUME_TOTAL") == str(total_iters) and kv.get("DESTROY_TOTAL") == str(total_iters) and kv.get("LIVE_WORD_TOTAL") == str(exp_live_word) and kv.get("LIVE_CHECKSUM_TOTAL") == str(exp_live_sum), "")
                cc("summary_point_counts", all(kv.get(k) == str(n) for k, n in point_expect.items()), repr({k: kv.get(k) for k in point_expect}))
                # cleanup/publish points: count 0 = no covered sample; their printed max 0 is host initial value, NOT an observed depth
                cc("summary_point_max_depths_sampled_points", all(kv.get(k) == str(n) for k, n in point_max_expect.items()), repr({k: kv.get(k) for k in point_max_expect}))
                cc("summary_samples_and_totals", kv.get("SAMPLES_ENTRY") == str(exp_samples_entry) and kv.get("SAMPLES_RESUME") == str(exp_samples_resume) and kv.get("SAMPLES_DESTROY") == str(total_iters) and kv.get("TOTAL_MAX_ENTRY_DEPTH") == str(stc["entry"]) and kv.get("TOTAL_MAX_RESUME_DEPTH") == str(stc["resume"]) and kv.get("TOTAL_MAX_DESTROY_DEPTH") == str(stc["destroy"]), f"samples={kv.get('SAMPLES_ENTRY')}/{kv.get('SAMPLES_RESUME')}/{kv.get('SAMPLES_DESTROY')}")
                cc("measured_stats_constant_static", st_entry["n"] == MEASURED and st_entry["min"] == st_entry["max"] == stc["entry"] and st_resume["min"] == st_resume["max"] == stc["resume"] and st_destroy["min"] == st_destroy["max"] == stc["destroy"] and st_entry["stdev"] == 0.0 and st_resume["stdev"] == 0.0 and st_destroy["stdev"] == 0.0, f"{fmt_stats(st_entry)} | {fmt_stats(st_resume)} | {fmt_stats(st_destroy)}")
    try: load1 = open("/proc/loadavg").read().strip()
    except Exception: load1 = "LOADAVG_MISSING"
    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    result = "PASS" if not failed else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(STEP, "logs", f"run-step19-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 19 run {run_id}: native stack entry/resume/destroy, 8 cells O0/O2 x direct/indirect x small/large, hook completion after acknowledgement (no file, no libuv), dynamic RSP sampler + static frame chain\n")
        fh.write(f"run_id=step19-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write("treatment=O0: opt -passes=default<O0> + llc -O0 | O2: opt -passes=default<O2> + llc -O2 | common input accepted Step 17 post-lowering | host g++ -O2 -mno-red-zone identical both variants, -Wl,--wrap,malloc -Wl,--wrap,free, no -luv | seed=%d warmup=%d measured=%d execution_order=O0(direct/small,direct/large,indirect/small,indirect/large),O2(same) sequential subprocesses, no parallelism\n" % (SEED, WARMUP, MEASURED))
        fh.write("dynamic_definition=per phase in main (same thread): baseline_sp=RSP read immediately before the phase call statement, phase flag set, iter_max reset; sampled host functions (wrap malloc/free and silent adapter_*) read RSP as first statement after endbr64 (sample_alloc=0 in this exe, verified below), depth=baseline_sp-sampled_RSP while flag active, flag cleared immediately after phase call returns at host statement; per-iteration entry/resume/destroy depths printed after all three phases between iterations; peaks never summed across phases; persistent heap frame (40/72B) is never on the native stack and is not part of depth\n")
        fh.write("phase_calls=entry: host->call_entry_direct_<t> (direct) or call_entry_indirect(selected_fn,...) (indirect) in generated object; resume: host->adapter_resume_or_destroy(handle,false) generated helper->frame slot0 .resume; destroy: host->adapter_resume_or_destroy(handle,true)->frame slot1 .destroy after completed resume\n")
        fh.write("static_definition=frame_alloc(F)=rsp decrease from F entry to first call/unconditional-jmp/ret in exe objdump layout order (push=8, sub rsp imm, pop/add negative); chain depth to a sampled callee entry = 8 per call level (return address) inherited through tail jumps (0) + sum of caller frame_allocs along the covered path; sampled host functions have sample_alloc=0 so observed depth must equal chain depth to their entry; boundaries/coverage and unknown segments are stated per phase below and in observation-step19.md\n")
        fh.write("unknown_segments=entry: after __wrap_malloc tail-jmp entry, additional depth inside libc __real_malloc is UNKNOWN (lower bound additional 0, upper bound unknown, NOT zero as a total-chain bound); resume covered path: sampled adapters are leaf frame-0 no-call functions in this exe (additional depth beyond their entry proven 0 for those bodies; an untaken O0 resume cleanup branch calling free exists in code but is not on the covered successful path); destroy: additional depth inside libc __real_free after __wrap_free entry is UNKNOWN likewise; unsampled points cleanup_once/publish_rejected have count 0 on covered path (no sample, max not applicable — printed host initial 0 is not an observed depth)\n")
        fh.write(f"worktree={WT} LD_LIBRARY_PATH={LD} L={L}\n")
        fh.write(f"conditions uname={out_un.strip()!r} cpu={cpu!r} loadavg_start={load0!r} loadavg_end={load1!r}\n")
        fh.write("input_sha256:\n")
        for p, d in inputs.items(): fh.write(f"  {p} sha256={d}\n")
        fh.write(f"hook_payload={HOOK_PAYLOAD!r} len={len(HOOK_PAYLOAD)} first_byte=104 seed={SEED} warmup={WARMUP} measured={MEASURED}\n")
        fh.write(f"versions={ver!r}\n")
        fh.write(f"frames_expected={FRAMES!r}\n")
        for vname in ("o0", "o2"):
            v = variants[vname]
            fh.write(f"\n## variant {vname}\n")
            fh.write(f"ir={v['ir']} sha256={v['sha256']} size={v['bytes']} opt_exit={v['opt_exit']} verify_exit={v['verify_exit']} llc_level={v['llc_level']}\n")
            fh.write(f"frame_sizes={ {t: v[f'frame_{t}'] for t in TARGETS} !r} malloc_resolved={ {t: v[f'malloc_{t}'] for t in TARGETS} !r}\n")
            fh.write(f"obj={v['obj']} sha256={v['obj_sha']} size={v['obj_size']} llc_exit={v['llc_exit']} text_size={v['text_size']} text_sha256={v['text_sha']} undefined_syms={v['undef_syms']!r}\n")
            fh.write(f"exe={v['exe']} sha256={v['exe_sha']} size={v['exe_size']} build_exit={v['build_exit']} build_argv={v['build_argv']!r} undefined_syms={v['exe_undef_syms']!r}\n")
            fh.write(f"static_frame_alloc_exe={v['A']!r}\n")
            fh.write(f"static_sample_alloc_exe={v['sampleA']!r} (None=no rsp sample instruction in function; sampled host functions must be 0)\n")
            fh.write(f"static_min_rsp_disp_exe={v['mindisp']!r} (None=no rsp-relative operand; negative would be below-RSP use)\n")
            fh.write(f"static_call_targets_exe={v['targets']!r}\n")
            for mode in MODES:
                for t in TARGETS:
                    s = v["static"][(mode, t)]
                    fh.write(f"static_chain variant={vname} mode={mode} target={t} entry_to_callee_entry={s['entry']} resume_to_adapter_entry={s['resume']} destroy_to_free_entry={s['destroy']} terms: {s['terms']}\n")
        fh.write("\n## cells (measured depths only in stats; raw per-iteration STACK lines in command records below)\n")
        for c in cells:
            fh.write(f"cell variant={c['variant']} mode={c['mode']} target={c['target']} exit={c['exit']} argv={c['argv']!r} static_entry_resume_destroy={c['static']['entry']}/{c['static']['resume']}/{c['static']['destroy']}\n")
            fh.write(f"  entry_depth {fmt_stats(c['st_entry'])}\n")
            fh.write(f"  resume_depth {fmt_stats(c['st_resume'])}\n")
            fh.write(f"  destroy_depth {fmt_stats(c['st_destroy'])}\n")
            fh.write(f"  point_max_depths malloc={c['kv'].get('POINT_MAX_DEPTH_MALLOC_WRAP')} submit={c['kv'].get('POINT_MAX_DEPTH_SUBMIT')} live_word={c['kv'].get('POINT_MAX_DEPTH_LIVE_WORD')} tag={c['kv'].get('POINT_MAX_DEPTH_TAG')} count={c['kv'].get('POINT_MAX_DEPTH_COUNT')} first={c['kv'].get('POINT_MAX_DEPTH_FIRST')} checksum={c['kv'].get('POINT_MAX_DEPTH_LIVE_CHECKSUM')} store={c['kv'].get('POINT_MAX_DEPTH_STORE')} free={c['kv'].get('POINT_MAX_DEPTH_FREE_WRAP')} cleanup_once_count={c['kv'].get('POINT_COUNT_CLEANUP_ONCE')} publish_rejected_count={c['kv'].get('POINT_COUNT_PUBLISH_REJECTED')}\n")
            fh.write(f"  denominator_confirmations={c['kv'].get('CONFIRMED_PAIRS_MEASURED')} samples_entry_resume_destroy={c['kv'].get('SAMPLES_ENTRY')}/{c['kv'].get('SAMPLES_RESUME')}/{c['kv'].get('SAMPLES_DESTROY')}\n")
        fh.write("\nchecks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)} checks_failed={len(failed)}\n")
        fh.write("--- command records ---\n")
        for label, argv, rc, o, e, to in recs:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc} timeout={to}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nRESULT={result}\n")
    print(f"run-{run_id}: checks={passed}/{len(checks)} RESULT={result} log={log} log_bytes={os.path.getsize(log)}")
    for c in cells:
        print(f"  {c['variant']} {c['mode']:8s} {c['target']:5s} entry={c['st_entry']['max']} resume={c['st_resume']['max']} destroy={c['st_destroy']['max']} static={c['static']['entry']}/{c['static']['resume']}/{c['static']['destroy']}")
    return result == "PASS"

def main():
    ok = True
    for rid in ("001", "002", "003"):
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
