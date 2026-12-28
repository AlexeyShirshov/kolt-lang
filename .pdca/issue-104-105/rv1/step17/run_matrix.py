#!/usr/bin/env python3
"""Step 17 runner: 8-cell matrix O0/O2 x direct/indirect x small/large.

Treatment: opt -passes=default<O0|O2> + llc -O0|-O2 on the common
Step 17 post-lowering module (genuine CoroEarly/Split/Elide/Cleanup
already applied by gen17). Host identical g++ -O2 both variants.
Each cell: warmup=20 + measured=100 successful reads, seed=67.
Frame metric classified in-host (--wrap malloc, ptr==handle).
Exit 0 iff every check in all three runs passes."""
import collections, datetime, hashlib, os, re, struct, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step17"
HOST_SRC = STEP + "/src/host.cpp"
GEN_SRC = STEP + "/src/gen17.cpp"
PRE = STEP + "/ir/pre-lowering.ll"
POST = STEP + "/ir/post-lowering.ll"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step17-boundary.md"
HOST16 = WT + "/.pdca/issue-104-105/rv1/step16/src/host.cpp"
EXPECTED_HEAD = "708961da585d796a4e87c955e0f006bb785ff450"
EXPECTED_GEN = "8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"
EXPECTED_HOST = "bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"
EXPECTED_PRE = "a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a"
EXPECTED_POST = "8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551"
EXPECTED_PLAN = "e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588"
EXPECTED_HOST16 = "f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f"
EXPECTED = b"libuv-host-step2-ok\n"
SEED = EXPECTED[0] - 41
WARMUP, MEASURED = 20, 100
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
def run_cmd(argv, env_ld=False, timeout=180):
    env = dict(os.environ)
    if env_ld: env["LD_LIBRARY_PATH"] = LD
    try:
        p = subprocess.run(argv, cwd=WT, capture_output=True, text=True, env=env, timeout=timeout)
        return p.returncode, p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        return -999, out, err, True
def parse_events(text):
    events = {}; order = []
    for ln in text.splitlines():
        if not ln.startswith("EVENT "): continue
        toks = ln.split(); d = {}
        for t in toks:
            if "=" in t:
                k, v = t.split("=", 1); d[k] = v
        name = d.get("name")
        if name:
            events.setdefault(name, []).append(d); order.append(d)
    return events, order
def parse_kv(text):
    kv = {}
    for ln in text.splitlines():
        m = re.match(r"^([A-Z0-9_]+)=(.*)$", ln.strip())
        if m: kv[m.group(1)] = m.group(2).strip()
    return kv
def iv(d, k, default=-999):
    try: return int(d.get(k, default))
    except (TypeError, ValueError): return default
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
    # %suspend_read_<t>.Frame = type { ... } -> (size, align, elems)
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
    # resolve malloc arg: literal, or %size.ext = zext i32 N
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
    fixture = os.path.join(bdir, "input.txt")
    with open(fixture, "wb") as fh: fh.write(EXPECTED)
    checks = []
    def check(name, ok, detail=""): checks.append((name, bool(ok), detail))
    recs = []
    def rec(label, argv, env_ld=False, timeout=180):
        rc, o, e, to = run_cmd(argv, env_ld, timeout)
        recs.append((label, argv, rc, o, e, to)); return rc, o, e, to
    inputs = {p: sha(p) for p in (POST, PRE, GEN_SRC, HOST_SRC, HOST16, PLAN)}
    check("gen17_sha", inputs[GEN_SRC] == EXPECTED_GEN, inputs[GEN_SRC])
    check("host17_sha", inputs[HOST_SRC] == EXPECTED_HOST, inputs[HOST_SRC])
    check("pre_sha", inputs[PRE] == EXPECTED_PRE, inputs[PRE])
    check("post_sha", inputs[POST] == EXPECTED_POST, inputs[POST])
    check("plan_sha", inputs[PLAN] == EXPECTED_PLAN, inputs[PLAN])
    check("step16_host_preserved_sha", inputs[HOST16] == EXPECTED_HOST16, inputs[HOST16])
    check("fixture", len(EXPECTED) == 20 and (SEED + 41) % 256 == EXPECTED[0], f"seed={SEED}")
    rc_top, out_top, _, _ = rec("git top", ["git", "rev-parse", "--show-toplevel"], timeout=30)
    rc_head, out_head, _, _ = rec("git head", ["git", "rev-parse", "HEAD"], timeout=30)
    rc_br, out_br, _, _ = rec("git branch", ["git", "branch", "--show-current"], timeout=30)
    check("git_binding", rc_top == 0 and out_top.strip() == WT and rc_head == 0 and out_head.strip() == EXPECTED_HEAD and out_br.strip() == "experiment/104-105-native-async", f"{out_top.strip()} {out_head.strip()} {out_br.strip()}")
    ver = {}
    for nm in ("llvm-config", "opt", "llc"):
        rc, o, e, _ = rec(f"{nm} --version", [os.path.join(BIN, nm), "--version"], True, 60)
        ver[nm] = (rc, o.splitlines()[0] if o.strip() else e.strip())
        check(f"kit_{nm}_version_exit0", rc == 0 and "14.0.0" in ver[nm][1], ver[nm][1])
    # ---- pre-lowering live-state structure ----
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
            terms_after = sum(1 for ln in body if "%live.term." in ln)
            check("pre_large_8_live_words_before_suspend", len(words) == 8 and 0 <= first_word < first_suspend, f"words={len(words)} first_word={first_word} first_suspend={first_suspend}")
            check("pre_large_live_terms_used_after", terms_after >= 8 and "@adapter_live_checksum(" in joined, f"terms={terms_after}")
            check("pre_large_expected_also_before", "%expected" in joined, "")
        else:
            check("pre_small_no_live_calls", "@adapter_live_word(" not in joined and "@adapter_live_checksum(" not in joined, "")
    check("pre_direct_callers_call_ramps", "@suspend_read_small(" in "\n".join(pre_bodies.get("call_entry_direct_small", [])) and "@suspend_read_large(" in "\n".join(pre_bodies.get("call_entry_direct_large", [])), "")
    ind = "\n".join(pre_bodies.get("call_entry_indirect", []))
    check("pre_indirect_caller_indirect_call", re.search(r"call i8\* %\w+\(i32", ind) is not None and "@suspend_read_" not in ind, ind.strip().splitlines()[2] if len(ind.strip().splitlines()) > 2 else ind[:120])
    check("pre_indirect_signature_is_shared_abi", "(i8* (i32, i8*, i8*)*" in pre_text, "")
    for t in TARGETS:
        sz_, al_, elems = frame_layout(post_text, t)
        check(f"post_frame_{t}_layout", (sz_, al_) == FRAMES[t], f"size={sz_} align={al_} elems={len(elems)}")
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
        coro_defs = [n for n in bodies if n.startswith("suspend_read_")]
        check(f"{vname}_ir_both_targets_outlined", all(("suspend_read_" + t + ".resume") in bodies and ("suspend_read_" + t + ".destroy") in bodies for t in TARGETS), repr(sorted(coro_defs)))
        for t in TARGETS:
            sz_, al_, elems = frame_layout(irtext, t)
            ms, raw = malloc_size_in_body(bodies.get("suspend_read_" + t, []))
            v[f"frame_{t}"] = (sz_, al_); v[f"malloc_{t}"] = (ms, raw)
            check(f"{vname}_frame_{t}_layout_same", (sz_, al_) == FRAMES[t], f"size={sz_} align={al_}")
            check(f"{vname}_malloc_{t}_retained_expected", ms == FRAMES[t][0], f"malloc={ms} raw={raw}")
            check(f"{vname}_{t}_resume_live_calls", (sum(1 for ln in bodies.get("suspend_read_" + t + ".resume", []) if "@adapter_live_checksum(" in ln) >= 1) if t == "large" else ("@adapter_live_" not in "\n".join(bodies.get("suspend_read_" + t + ".resume", []))), "")
        indb = "\n".join(bodies.get("call_entry_indirect", []))
        check(f"{vname}_ir_indirect_call_preserved", re.search(r"call i8\* %", indb) is not None and "@suspend_read_" not in indb, "")
        check(f"{vname}_ir_direct_calls_preserved", "@suspend_read_small(" in "\n".join(bodies.get("call_entry_direct_small", [])) and "@suspend_read_large(" in "\n".join(bodies.get("call_entry_direct_large", [])), "")
    for vname in ("o0", "o2"):
        v = variants[vname]
        objp = os.path.join(bdir, f"{vname}.o")
        rc, o, e, to = rec(f"llc {vname}", [os.path.join(BIN, "llc"), "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-relocation-model=pic", v["llc_level"], v["ir"], "-o", objp], True)
        v["obj"] = objp; v["llc_exit"] = rc
        check(f"{vname}_llc_exit0", rc == 0 and not to and sz(objp) > 0, f"exit={rc}")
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
        check(f"{vname}_obj_undefined_adapter_malloc", all(s in insp["nm_u"][1] for s in ("malloc", "free", "adapter_submit_read", "adapter_live_checksum", "adapter_live_word")), "")
        # per-cell comparable code scope: caller + that target's set present
        cell_bytes = {}
        for mode in MODES:
            for t in TARGETS:
                caller = "call_entry_" + ("direct_" + t if mode == "direct" else "indirect")
                members = [caller] + [s for s in target_set(t) if s in nm_s]
                total = sum(nm_s.get(s, (0, 0))[1] for s in members)
                cell_bytes[(vname, mode, t)] = (total, members)
                check(f"{vname}_cell_{mode}_{t}_scope_symbols", caller in nm_s and all(s in nm_s for s in target_set(t)[:3]), f"members={members} bytes={total}")
        v["cell_bytes"] = cell_bytes
        # machine-code entry-call shape per caller
        for t in TARGETS:
            dsec = "\n".join(secs.get("call_entry_direct_" + t, []))
            check(f"{vname}_asm_direct_{t}_callq_ramp", re.search(r"callq\s", dsec) is not None and "callq *" not in dsec and ("R_X86_64_PLT32\t" in dsec) and (f"suspend_read_{t}" in dsec), dsec.replace("\n", " | ")[:220])
        isec = "\n".join(secs.get("call_entry_indirect", []))
        check(f"{vname}_asm_indirect_callq_star", re.search(r"callq\s+\*", isec) is not None and "R_X86_64_PLT32" not in isec and "suspend_read_" not in isec, isec.replace("\n", " | ")[:220])
    # ---- host builds + 8 executions ----
    for vname in ("o0", "o2"):
        v = variants[vname]
        exe = os.path.join(bdir, f"host-{vname}")
        argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror", HOST_SRC, v["obj"], "-o", exe, "-luv", "-Wl,--wrap,malloc", "-Wl,--wrap,free"]
        rc, o, e, to = rec(f"build host {vname}", argv, timeout=180)
        v["exe"] = exe; v["exe_sha"] = sha(exe); v["exe_size"] = sz(exe); v["build_argv"] = argv; v["build_exit"] = rc
        check(f"{vname}_host_build_exit0", rc == 0 and not to and sz(exe) > 0, f"exit={rc}")
        rc2, o2, e2, _ = rec(f"exe nm {vname}", [os.path.join(BIN, "llvm-nm"), "-g", "-S", "--defined-only", exe], True, 120)
        v["exe_syms"] = parse_nm_sizes(o2); v["exe_nm_exit"] = rc2
        check(f"{vname}_exe_nm_exit0", rc2 == 0, f"exit={rc2}")
        for sym in ("suspend_read_small", "suspend_read_large", "call_entry_direct_small", "call_entry_direct_large", "call_entry_indirect", "adapter_coro_done", "adapter_resume_or_destroy", "__wrap_malloc", "__wrap_free"):
            check(f"{vname}_exe_defines_{sym}", sym in v["exe_syms"], sym)
    check("host_build_argv_identical_except_obj_exe",
          [x.replace(variants["o0"]["obj"], "OBJ").replace(variants["o0"]["exe"], "EXE") for x in variants["o0"]["build_argv"]] ==
          [x.replace(variants["o2"]["obj"], "OBJ").replace(variants["o2"]["exe"], "EXE") for x in variants["o2"]["build_argv"]], "")
    cells = []
    for vname in ("o0", "o2"):
        v = variants[vname]
        for mode in MODES:
            for t in TARGETS:
                argv = [v["exe"], fixture, str(SEED), str(WARMUP), str(MEASURED), mode, t]
                rc, out, err, to = rec(f"host run {vname} {mode} {t}", argv, timeout=180)
                evs, order = parse_events(out); kv = parse_kv(out)
                cells.append({"variant": vname, "mode": mode, "target": t, "argv": argv, "exit": rc, "out": out, "err": err, "timeout": to, "ev": evs, "kv": kv})
                P = f"cell_{vname}_{mode}_{t}"
                def cc(name, ok, detail=""): check(f"{P}_{name}", ok, detail)
                exp_size = FRAMES[t][0]
                cc("run_exit0", rc == 0 and not to, f"exit={rc} timeout={to}")
                cc("result_mode_target", kv.get("RESULT") == "OK" and kv.get("MODE") == "matrix_generated_coroutine_repeated_reads" and kv.get("ENTRY_MODE") == mode and kv.get("SELECTED_TARGET") == t, repr({k: kv.get(k) for k in ("RESULT", "ENTRY_MODE", "SELECTED_TARGET")}))
                cc("summary_counts", kv.get("SUCCESSFUL_WARMUP_READS") == str(WARMUP) and kv.get("SUCCESSFUL_MEASURED_READS") == str(MEASURED) and kv.get("ITERATIONS_COMPLETED") == str(WARMUP + MEASURED) and kv.get("LOOP_OK") == "1" and kv.get("READS_OK") == "1", "")
                total_iters = WARMUP + MEASURED
                for ename in ("iteration_begin", "iteration_complete", "frame_allocation_classified", "frame_free_classified", "suspend_read_call_begin", "suspend_read_returned", "adapter_submit_read_returned", "read_callback", "resume_begin", "resume_end", "destroy_begin", "adapter_store_result_valid"):
                    cc(f"event_{ename}_count", len(evs.get(ename, [])) == total_iters, f"{len(evs.get(ename, []))} vs {total_iters}")
                cc("submit_real_libuv", all(d.get("rc") == "0" and d.get("source") == "LIBUV" and d.get("libuv_called") == "1" and d.get("offset") == "0" for d in evs.get("adapter_submit_read_returned", [])), "")
                cc("pending_yield_mode_tokens", all(d.get("done") == "0" and d.get("direct_call") == ("1" if mode == "direct" else "0") and d.get("indirect_call") == ("1" if mode == "indirect" else "0") and d.get("entry_mode") == mode and d.get("selected_target") == t for d in evs.get("suspend_read_returned", [])), "")
                cc("call_begin_selection_tokens", all(d.get("entry_mode") == mode and d.get("selected_target") == t for d in evs.get("suspend_read_call_begin", [])), "")
                # selected fn ptr equals the runtime ramp address of the chosen target
                mfn = re.search(r"suspend_read_" + t + r"_ptr=(0x[0-9a-f]+)", out)
                ramp_runtime = mfn.group(1) if mfn else ""
                cc("selected_fn_is_chosen_ramp", ramp_runtime not in ("",) and all(d.get("selected_fn_ptr") == ramp_runtime for d in evs.get("suspend_read_call_begin", [])), f"ramp={ramp_runtime}")
                cc("store_true_all", all(d.get("value") == "1" for d in evs.get("adapter_store_result_valid", [])), "")
                cc("read_callback_result20_all", all(d.get("result") == "20" for d in evs.get("read_callback", [])), "")
                ic = evs.get("iteration_complete", [])
                cc("iterations_all_ok", all(d.get("ok") == "1" and d.get("successful") == "1" and d.get("read_n") == "20" and d.get("copied_count") == "20" and d.get("result_valid") == "1" and d.get("resume_count") == "1" and d.get("destroy_count") == "1" and d.get("entry_mode") == mode and d.get("selected_target") == t for d in ic), "")
                if t == "large":
                    cc("live_calls_per_iteration", all(iv(d, "live_word_calls") == 8 and iv(d, "live_checksum_calls") == 1 for d in ic) and len(evs.get("adapter_live_word_call", [])) == 8 * total_iters and len(evs.get("adapter_live_checksum_call", [])) == total_iters, f"word_events={len(evs.get('adapter_live_word_call', []))}")
                else:
                    cc("no_live_calls", all(iv(d, "live_word_calls") == 0 and iv(d, "live_checksum_calls") == 0 for d in ic) and len(evs.get("adapter_live_word_call", [])) == 0 and len(evs.get("adapter_live_checksum_call", [])) == 0, "")
                fa = evs.get("frame_allocation_classified", [])
                meas_fa = [d for d in fa if d.get("phase") == "measured"]
                meas_ok = [d for d in ic if d.get("phase") == "measured" and d.get("successful") == "1"]
                recomputed_alloc = sum(iv(d, "matched") for d in meas_fa)
                recomputed_bytes = sum(iv(d, "requested_size") for d in meas_fa if iv(d, "matched") > 0)
                cc("frame_alloc_all_matched_expected", all(iv(d, "matched") == 1 and iv(d, "requested_size") == exp_size and iv(d, "candidate_overflow") == 0 for d in fa), f"exp_size={exp_size}")
                cc("frame_alloc_recomputed", len(meas_ok) == MEASURED and recomputed_alloc == MEASURED and recomputed_bytes == exp_size * MEASURED and kv.get("MEASURED_FRAME_ALLOCATIONS") == str(recomputed_alloc) and kv.get("MEASURED_FRAME_ALLOCATED_BYTES") == str(recomputed_bytes) and kv.get("FRAME_ALLOC_PER_SUCCESSFUL_READ_Q6") == "1000000" and kv.get("FRAME_BYTES_PER_SUCCESSFUL_READ_Q6") == str(exp_size * 1000000), f"alloc={recomputed_alloc} bytes={recomputed_bytes}")
                ff = evs.get("frame_free_classified", [])
                cc("frame_free_exactly_one_each", all(iv(d, "matched") == 1 for d in ff), f"measured_free_summary={kv.get('MEASURED_FRAME_FREE_MATCHED')}")
                snap = evs.get("measurement_snapshot", [{}])[0] if evs.get("measurement_snapshot") else {}
                total_alloc_events = sum(iv(d, "matched") for d in fa)
                cc("snapshot_delta_matches", len(evs.get("measurement_snapshot", [])) == 1 and iv(snap, "frame_alloc_calls") == total_alloc_events - recomputed_alloc and iv(snap, "iteration") == WARMUP, f"snap_iter={snap.get('iteration')}")
                # matched caller inside the chosen ramp in the exe image
                try: ramp_addr = int(ramp_runtime, 16)
                except ValueError: ramp_addr = -1
                ssym = v["exe_syms"].get("suspend_read_" + t, (0, -1))
                offsets = []
                for d in fa:
                    try: offsets.append(int(d.get("matched_caller", "0"), 16) - ramp_addr)
                    except ValueError: offsets.append(-999)
                cc("matched_caller_inside_ramp", ramp_addr > 0 and ssym[1] > 0 and offsets and all(0 <= x < ssym[1] for x in offsets), f"offsets={sorted(set(offsets))} sym_size={ssym[1]}")
                cells[-1].update({"recomputed_alloc": recomputed_alloc, "recomputed_bytes": recomputed_bytes, "denominator": len(meas_ok), "caller_offsets": sorted(set(offsets)), "expected_size": exp_size})
    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    result = "PASS" if not failed else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(STEP, "logs", f"run-step17-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 17 run {run_id}: 8-cell matrix O0/O2 x direct/indirect x small/large generated coroutine\n")
        fh.write(f"run_id=step17-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"treatment=O0: opt -passes=default<O0> + llc -O0 | O2: opt -passes=default<O2> + llc -O2 | common input Step 17 post-lowering (gen17 CoroEarly/Split/Elide/Cleanup) | host g++ -O2 identical both variants (background constant)\n")
        fh.write(f"cell_code_scope=caller(call_entry_direct_<t>|call_entry_indirect) + suspend_read_<t> + .resume + .destroy (+ .cleanup when a separate body exists); helpers adapter_coro_done/adapter_resume_or_destroy and other module functions excluded (shared dispatch/resume glue, not the entry+target scope)\n")
        fh.write(f"worktree={WT} LD_LIBRARY_PATH={LD} L={L}\n")
        fh.write("input_sha256:\n")
        for p, d in inputs.items(): fh.write(f"  {p} sha256={d}\n")
        fh.write(f"fixture={fixture} len={len(EXPECTED)} sha256={sha(fixture)} hex={EXPECTED.hex()} seed={SEED} warmup={WARMUP} measured={MEASURED}\n")
        fh.write(f"versions={ver!r}\n")
        fh.write(f"frames_expected={FRAMES!r}\n")
        for vname in ("o0", "o2"):
            v = variants[vname]
            fh.write(f"\n## variant {vname}\n")
            fh.write(f"ir={v['ir']} sha256={v['sha256']} size={v['bytes']} opt_exit={v['opt_exit']} verify_exit={v['verify_exit']} llc_level={v['llc_level']}\n")
            fh.write(f"frame_sizes={ {t: v[f'frame_{t}'] for t in TARGETS} !r} malloc_resolved={ {t: v[f'malloc_{t}'] for t in TARGETS} !r}\n")
            fh.write(f"obj={v['obj']} sha256={v['obj_sha']} size={v['obj_size']} llc_exit={v['llc_exit']} text_size={v['text_size']} text_sha256={v['text_sha']}\n")
            fh.write(f"symbols_nm_S={v['syms']!r}\n")
            for (vn, mode, t), (total, members) in sorted(v["cell_bytes"].items()):
                fh.write(f"cell_code_bytes variant={vn} mode={mode} target={t} bytes={total} members={members!r}\n")
            fh.write(f"exe={v['exe']} sha256={v['exe_sha']} size={v['exe_size']} build_exit={v['build_exit']}\n")
        fh.write("\n## cells\n")
        for c in cells:
            fh.write(f"cell variant={c['variant']} mode={c['mode']} target={c['target']} exit={c['exit']} timeout={c['timeout']} argv={c['argv']!r} recomputed_alloc={c.get('recomputed_alloc')} recomputed_bytes={c.get('recomputed_bytes')} denominator={c.get('denominator')} expected_frame_bytes={c.get('expected_size')} caller_offsets={c.get('caller_offsets')!r} alloc_per_read_Q6={c['kv'].get('FRAME_ALLOC_PER_SUCCESSFUL_READ_Q6')} bytes_per_read_Q6={c['kv'].get('FRAME_BYTES_PER_SUCCESSFUL_READ_Q6')} frame_free_measured={c['kv'].get('MEASURED_FRAME_FREE_MATCHED')}\n")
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
        print(f"  {c['variant']} {c['mode']:8s} {c['target']:5s} alloc={c.get('recomputed_alloc')}/{c.get('denominator')} bytes={c.get('recomputed_bytes')} frameB={c.get('expected_size')}")
    return result == "PASS"

def main():
    ok = True
    for rid in ("001", "002", "003"):
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
