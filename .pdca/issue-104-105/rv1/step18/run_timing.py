#!/usr/bin/env python3
"""Step 18 runner: suspend/resume timing on the accepted 8-cell matrix.

Treatment: opt -passes=default<O0|O2> + llc -O0|-O2 on the common
accepted Step 17 post-lowering module (gen17 CoroEarly/Split/Elide/
Cleanup); objects must be byte-identical to Step 17 canonical
run-001 objects. Host (step18/src/host.cpp) identical g++ -O2 both
variants, linked WITHOUT -luv and without --wrap: synchronous
main-thread hook completion after yield acknowledgement, no file,
no uv_fs_read, no libuv worker wait. Intervals: entry (t0->t1)
and resume (t2->t3) around the generated entry/resume calls;
inter-interval acknowledgement+publish (t1->t2) and separate
destroy excluded from pair_ns. seed=63, warmup=500, measured=2000
confirmed pairs per cell. Exit 0 iff every check in all 3 runs passes."""
import datetime, hashlib, math, os, re, struct, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step18"
STEP17 = WT + "/.pdca/issue-104-105/rv1/step17"
HOST_SRC = STEP + "/src/host.cpp"
POST = STEP17 + "/ir/post-lowering.ll"
PRE = STEP17 + "/ir/pre-lowering.ll"
GEN17 = STEP17 + "/src/gen17.cpp"
HOST17 = STEP17 + "/src/host.cpp"
HOST15 = WT + "/.pdca/issue-104-105/rv1/step15/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step18-boundary.md"
EXPECTED_HEAD = "89882b0c507611050b570f3dcdaafe3db48c3c90"
EXPECTED_HOST = "8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9"
EXPECTED_POST = "8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551"
EXPECTED_PRE = "a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a"
EXPECTED_GEN17 = "8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"
EXPECTED_HOST17 = "bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"
EXPECTED_HOST15 = "d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
EXPECTED_PLAN = "a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3"
EXPECTED_OBJ = {"o0": "f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
                "o2": "63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925"}
EXPECTED_IR = {"o0": "7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
               "o2": "6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b"}
HOOK_PAYLOAD = b"hook-step18-ok\n"
SEED = HOOK_PAYLOAD[0] - 41  # 63: (seed+41) & 0xff == 'h' == 104
WARMUP, MEASURED = 500, 2000
HOME = os.path.expanduser("~")
L = HOME + "/.local/llvm-14/usr/lib/llvm-14"
BIN = L + "/bin"
LD = L + "/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"
TARGETS = ("small", "large")
MODES = ("direct", "indirect")
FRAMES = {"small": (40, 8), "large": (72, 8)}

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
    inputs = {p: sha(p) for p in (POST, PRE, GEN17, HOST17, HOST15, HOST_SRC, PLAN)}
    check("host18_sha", inputs[HOST_SRC] == EXPECTED_HOST, inputs[HOST_SRC])
    check("post17_sha", inputs[POST] == EXPECTED_POST, inputs[POST])
    check("pre17_sha", inputs[PRE] == EXPECTED_PRE, inputs[PRE])
    check("gen17_preserved_sha", inputs[GEN17] == EXPECTED_GEN17, inputs[GEN17])
    check("host17_preserved_sha", inputs[HOST17] == EXPECTED_HOST17, inputs[HOST17])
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
    # comparable conditions recorded (no parallel execution in this runner)
    rc_un, out_un, _, _ = rec("uname", ["uname", "-a"], timeout=30)
    try: cpu = [ln for ln in open("/proc/cpuinfo") if ln.startswith("model name")][0].strip()
    except Exception: cpu = "CPUINFO_MISSING"
    try: load0 = open("/proc/loadavg").read().strip()
    except Exception: load0 = "LOADAVG_MISSING"
    check("conditions_recorded", rc_un == 0 and "x86_64" in out_un, out_un.strip()[:160])
    # ---- pre-lowering live-state structure (accepted Step 17 input) ----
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
    # ---- variants ----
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
        check(f"{vname}_obj_undefined_adapter_malloc", all(s in insp["nm_u"][1] for s in ("malloc", "free", "adapter_submit_read", "adapter_live_checksum", "adapter_live_word")), "")
        check(f"{vname}_obj_no_libuv_undefined", not any(s.startswith("uv_") for s in undef_syms), repr([s for s in undef_syms if s.startswith("uv_")]))
        cell_bytes = {}
        for mode in MODES:
            for t in TARGETS:
                caller = "call_entry_" + ("direct_" + t if mode == "direct" else "indirect")
                members = [caller] + [s for s in target_set(t) if s in nm_s]
                total = sum(nm_s.get(s, (0, 0))[1] for s in members)
                cell_bytes[(vname, mode, t)] = (total, members)
                check(f"{vname}_cell_{mode}_{t}_scope_symbols", caller in nm_s and all(s in nm_s for s in target_set(t)[:3]), f"members={members} bytes={total}")
        v["cell_bytes"] = cell_bytes
        for t in TARGETS:
            dsec = "\n".join(secs.get("call_entry_direct_" + t, []))
            check(f"{vname}_asm_direct_{t}_callq_ramp", re.search(r"callq\s", dsec) is not None and "callq *" not in dsec and ("R_X86_64_PLT32\t" in dsec) and (f"suspend_read_{t}" in dsec), dsec.replace("\n", " | ")[:220])
        isec = "\n".join(secs.get("call_entry_indirect", []))
        check(f"{vname}_asm_indirect_callq_star", re.search(r"callq\s+\*", isec) is not None and "R_X86_64_PLT32" not in isec and "suspend_read_" not in isec, isec.replace("\n", " | ")[:220])
        # resume dispatch is a separate path (frame-table indirect), recorded for distinction
        rsec = "\n".join(secs.get("adapter_resume_or_destroy", []))
        check(f"{vname}_asm_resume_helper_present", len(rsec) > 0, rsec.replace("\n", " | ")[:160])
    # ---- host builds + 8 timing executions ----
    for vname in ("o0", "o2"):
        v = variants[vname]
        exe = os.path.join(bdir, f"host-{vname}")
        argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror", HOST_SRC, v["obj"], "-o", exe]
        rc, o, e, to = rec(f"build host {vname}", argv, timeout=180)
        v["exe"] = exe; v["exe_sha"] = sha(exe); v["exe_size"] = sz(exe); v["build_argv"] = argv; v["build_exit"] = rc
        check(f"{vname}_host_build_exit0", rc == 0 and not to and sz(exe) > 0, f"exit={rc}")
        rc2, o2, e2, _ = rec(f"exe nm {vname}", [os.path.join(BIN, "llvm-nm"), "-g", "-S", "--defined-only", exe], True, 120)
        v["exe_syms"] = parse_nm_sizes(o2); v["exe_nm_exit"] = rc2
        check(f"{vname}_exe_nm_exit0", rc2 == 0, f"exit={rc2}")
        for sym in ("suspend_read_small", "suspend_read_large", "call_entry_direct_small", "call_entry_direct_large", "call_entry_indirect", "adapter_coro_done", "adapter_resume_or_destroy"):
            check(f"{vname}_exe_defines_{sym}", sym in v["exe_syms"], sym)
        rc3, o3, e3, _ = rec(f"exe nm undef {vname}", [os.path.join(BIN, "llvm-nm"), "-u", exe], True, 120)
        undef_exe = [ln.split()[-1].split("@")[0] for ln in o3.splitlines() if ln.strip()]
        v["exe_undef_syms"] = undef_exe
        check(f"{vname}_exe_nm_undef_exit0", rc3 == 0, f"exit={rc3}")
        check(f"{vname}_exe_no_libuv_undefined", not any(s.startswith("uv_") for s in undef_exe), repr([s for s in undef_exe if s.startswith("uv_")]))
        check(f"{vname}_exe_steady_clock_now_undefined", any("steady_clock" in s for s in undef_exe), repr([s for s in undef_exe if "steady" in s]))
    check("host_build_argv_identical_except_obj_exe",
          [x.replace(variants["o0"]["obj"], "OBJ").replace(variants["o0"]["exe"], "EXE") for x in variants["o0"]["build_argv"]] ==
          [x.replace(variants["o2"]["obj"], "OBJ").replace(variants["o2"]["exe"], "EXE") for x in variants["o2"]["build_argv"]], "")
    check("host_build_no_luv_no_wrap", "-luv" not in variants["o0"]["build_argv"] and not any(a.startswith("-Wl,--wrap") for a in variants["o0"]["build_argv"]), repr(variants["o0"]["build_argv"]))
    cells = []
    for vname in ("o0", "o2"):
        v = variants[vname]
        for mode in MODES:
            for t in TARGETS:
                argv = [v["exe"], str(SEED), str(WARMUP), str(MEASURED), mode, t]
                rc, out, err, to = rec(f"host run {vname} {mode} {t}", argv, timeout=300)
                kv = parse_kv(out)
                timing = [parse_tokens(ln) for ln in out.splitlines() if ln.startswith("TIMING ")]
                calib_line = next((ln for ln in out.splitlines() if ln.startswith("CALIB ")), "")
                calib = parse_tokens(calib_line)
                hstart_line = next((ln for ln in out.splitlines() if ln.startswith("HOST_START ")), "")
                hstart = parse_tokens(hstart_line)
                meas = [d for d in timing if d.get("phase") == "measured"]
                warm = [d for d in timing if d.get("phase") == "warmup"]
                st_entry = stats([iv(d, "entry_ns") for d in meas])
                st_resume = stats([iv(d, "resume_ns") for d in meas])
                st_pair = stats([iv(d, "pair_ns") for d in meas])
                st_gap = stats([iv(d, "gap_ns") for d in meas])
                st_destroy = stats([iv(d, "destroy_ns") for d in meas])
                cells.append({"variant": vname, "mode": mode, "target": t, "argv": argv, "exit": rc,
                              "kv": kv, "timing": timing, "calib": calib, "hstart": hstart,
                              "st_entry": st_entry, "st_resume": st_resume, "st_pair": st_pair,
                              "st_gap": st_gap, "st_destroy": st_destroy})
                P = f"cell_{vname}_{mode}_{t}"
                def cc(name, ok, detail=""): check(f"{P}_{name}", ok, detail)
                cc("run_exit0", rc == 0 and not to, f"exit={rc} timeout={to}")
                cc("result_mode_target", kv.get("RESULT") == "OK" and kv.get("MODE") == "timing_generated_coroutine_hook_pairs" and kv.get("ENTRY_MODE") == mode and kv.get("SELECTED_TARGET") == t, repr({k: kv.get(k) for k in ("RESULT", "ENTRY_MODE", "SELECTED_TARGET")}))
                cc("calib_recorded", calib.get("n") == "10000" and iv(calib, "median_ns") >= 0 and iv(calib, "min_ns") >= 0, calib_line[:160])
                ramp_ptr = hstart.get("suspend_read_" + t + "_ptr", "")
                cc("host_start_selection", hstart.get("entry_mode") == mode and hstart.get("selected_target") == t and hstart.get("selected_fn_ptr") == ramp_ptr and ramp_ptr not in ("", None) and hstart.get("submit_path") == "HOOK_NO_LIBUV" and hstart.get("no_file") == "1" and hstart.get("clock") == "steady_clock", f"ramp={ramp_ptr} sel={hstart.get('selected_fn_ptr')}")
                total_iters = WARMUP + MEASURED
                cc("timing_counts", len(timing) == total_iters and len(warm) == WARMUP and len(meas) == MEASURED and len(set(iv(d, "iteration") for d in timing)) == total_iters, f"timing={len(timing)} warm={len(warm)} meas={len(meas)}")
                cc("timing_all_ok_confirmed", all(d.get("ok") == "1" and d.get("done_before") == "0" and d.get("done_after") == "1" and d.get("result_valid") == "1" and d.get("resume_count") == "1" and d.get("destroy_count") == "1" and d.get("submit_source") == "3" and d.get("selected_fn_ptr") == ramp_ptr for d in timing), "")
                cc("timing_pair_arithmetic", all(iv(d, "pair_ns") == iv(d, "entry_ns") + iv(d, "resume_ns") and iv(d, "entry_ns") >= 0 and iv(d, "resume_ns") >= 0 and iv(d, "gap_ns") >= 0 and iv(d, "destroy_ns") >= 0 for d in timing), "")
                if t == "large":
                    cc("live_calls_per_iteration", all(iv(d, "live_word_calls") == 8 and iv(d, "live_checksum_calls") == 1 for d in timing), "")
                else:
                    cc("no_live_calls", all(iv(d, "live_word_calls") == 0 and iv(d, "live_checksum_calls") == 0 for d in timing), "")
                sum_e = sum(iv(d, "entry_ns") for d in meas); sum_r = sum(iv(d, "resume_ns") for d in meas)
                sum_p = sum(iv(d, "pair_ns") for d in meas); sum_g = sum(iv(d, "gap_ns") for d in meas); sum_d = sum(iv(d, "destroy_ns") for d in meas)
                exp_live_word = 8 * total_iters if t == "large" else 0
                exp_live_sum = total_iters if t == "large" else 0
                cc("summary_counts", kv.get("SUCCESSFUL_WARMUP") == str(WARMUP) and kv.get("SUCCESSFUL_MEASURED") == str(MEASURED) and kv.get("CONFIRMED_PAIRS_MEASURED") == str(MEASURED) and kv.get("ITERATIONS_COMPLETED") == str(total_iters) and kv.get("HOOK_SUBMIT_TOTAL") == str(total_iters) and kv.get("HOOK_PUBLISH_TOTAL") == str(total_iters) and kv.get("LIBUV_CALLED_TOTAL") == "0" and kv.get("READ_CALLBACK_TOTAL") == "0" and kv.get("RESUME_TOTAL") == str(total_iters) and kv.get("DESTROY_TOTAL") == str(total_iters) and kv.get("LIVE_WORD_TOTAL") == str(exp_live_word) and kv.get("LIVE_CHECKSUM_TOTAL") == str(exp_live_sum), "")
                cc("summary_sums_recomputed", kv.get("SUM_ENTRY_NS_MEASURED") == str(sum_e) and kv.get("SUM_RESUME_NS_MEASURED") == str(sum_r) and kv.get("SUM_PAIR_NS_MEASURED") == str(sum_p) and kv.get("SUM_GAP_NS_MEASURED") == str(sum_g) and kv.get("SUM_DESTROY_NS_MEASURED") == str(sum_d), f"sum_entry={sum_e} sum_resume={sum_r} sum_pair={sum_p}")
                cc("stats_present", st_entry["n"] == MEASURED and st_pair["n"] == MEASURED and st_pair["median"] >= 0, fmt_stats(st_pair))
    try: load1 = open("/proc/loadavg").read().strip()
    except Exception: load1 = "LOADAVG_MISSING"
    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    result = "PASS" if not failed else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(STEP, "logs", f"run-step18-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 18 run {run_id}: suspend/resume timing, 8 cells O0/O2 x direct/indirect x small/large, hook completion after acknowledgement (no file, no libuv)\n")
        fh.write(f"run_id=step18-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"treatment=O0: opt -passes=default<O0> + llc -O0 | O2: opt -passes=default<O2> + llc -O2 | common input accepted Step 17 post-lowering | host g++ -O2 identical both variants, no -luv, no --wrap | seed={SEED} warmup={WARMUP} measured={MEASURED} execution_order=O0(direct/small,direct/large,indirect/small,indirect/large),O2(same) sequential subprocesses, no parallelism\n")
        fh.write("interval_definitions=entry_ns: t0=steady_clock::now immediately before host entry call statement -> t1 immediately after entry returns (includes host->wrapper call, wrapper->ramp direct callq PLT (direct) or indirect callq *reg through fn (indirect), ramp coro.alloc branch, plain malloc(frame), coro.begin, expected add, for large 8 silent adapter_live_word calls, coro.save, silent adapter_submit_read HOOK branch (no uv_fs_read), suspend switch and ramp return, and t1 timestamp capture; excludes reset/resolve before t0, done-check/ack/publish, resume, destroy, printf, calibration, startup)\n")
        fh.write("interval_definitions_resume=resume_ns: t2 immediately before adapter_resume_or_destroy(handle,false) -> t3 immediately after it returns (includes generated helper branch, coro.resume load of ResumeFn from frame slot0 and indirect continuation call through frame table (distinct from entry indirect), continuation getters tag/count/first, validation arithmetic, for large term recomputation from frame fields + silent adapter_live_checksum, adapter_store_result_valid, final suspend and continuation return, and t3 timestamp capture; excludes ack/publish before t2, done-check after t3, separate destroy, printf)\n")
        fh.write("interval_definitions_gap_destroy=gap_ns=t2-t1 (excluded inter-interval acknowledgement+pending-check+hook-publish preparation, reported separately, NOT in pair_ns); destroy_ns measured separately around adapter_resume_or_destroy(handle,true) after t3 (NOT in pair_ns); pair_ns=entry_ns+resume_ns\n")
        fh.write("quantile_definition=linear interpolation on sorted samples at position q*(n-1)\n")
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
            fh.write(f"symbols_nm_S={v['syms']!r}\n")
            for (vn, mode, t), (total, members) in sorted(v["cell_bytes"].items()):
                fh.write(f"cell_code_bytes variant={vn} mode={mode} target={t} bytes={total} members={members!r}\n")
            fh.write(f"exe={v['exe']} sha256={v['exe_sha']} size={v['exe_size']} build_exit={v['build_exit']} undefined_syms={v['exe_undef_syms']!r}\n")
        fh.write("\n## cells (measured phase only; raw per-iteration TIMING lines in command records below)\n")
        for c in cells:
            fh.write(f"cell variant={c['variant']} mode={c['mode']} target={c['target']} exit={c['exit']} argv={c['argv']!r} calib={c['calib']!r}\n")
            fh.write(f"  entry_ns {fmt_stats(c['st_entry'])}\n")
            fh.write(f"  resume_ns {fmt_stats(c['st_resume'])}\n")
            fh.write(f"  pair_ns {fmt_stats(c['st_pair'])}\n")
            fh.write(f"  gap_ns_excluded {fmt_stats(c['st_gap'])}\n")
            fh.write(f"  destroy_ns_separate {fmt_stats(c['st_destroy'])}\n")
            fh.write(f"  sums_measured entry={c['kv'].get('SUM_ENTRY_NS_MEASURED')} resume={c['kv'].get('SUM_RESUME_NS_MEASURED')} pair={c['kv'].get('SUM_PAIR_NS_MEASURED')} gap={c['kv'].get('SUM_GAP_NS_MEASURED')} destroy={c['kv'].get('SUM_DESTROY_NS_MEASURED')} denominator_confirmed_pairs={c['kv'].get('CONFIRMED_PAIRS_MEASURED')}\n")
        fh.write("\nchecks:\n")
        for name, ok, detail in checks:
            fh.write(f"  {'PASS' if ok else 'FAIL'} {name} {detail}\n")
        fh.write(f"checks_passed={passed}/{len(checks)} checks_failed={len(failed)}\n")
        fh.write("--- command records ---\n")
        for label, argv, rc, o, e, to in recs:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc} timeout={to}\nstdout:\n"+(o if o else "(empty)\n"))
            if e: fh.write("stderr:\n"+e)
        fh.write(f"\nRESULT={result}\n")
    print(f"run-{run_id}: checks={passed}/{len(checks)} RESULT={result} log={log}")
    for c in cells:
        print(f"  {c['variant']} {c['mode']:8s} {c['target']:5s} entry_med={c['st_entry']['median']:.1f} resume_med={c['st_resume']['median']:.1f} pair_med={c['st_pair']['median']:.1f} pair_mean={c['st_pair']['mean']:.1f} calib_med={c['calib'].get('median_ns')}")
    return result == "PASS"

def main():
    ok = True
    for rid in ("001", "002", "003"):
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
