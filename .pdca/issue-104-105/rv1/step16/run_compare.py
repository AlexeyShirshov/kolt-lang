#!/usr/bin/env python3
"""Step 16 runner: ONE comparable O0/O2 pair for a direct call of the
generated coroutine, repeated in runs 001..003.

Treatment (recorded exactly in every log):
  common input  = accepted Step 9 post-lowering IR (real coroutine
                  lowering already applied by the accepted generator:
                  CoroEarly -> CoroSplit -> CoroElide -> CoroCleanup)
  O0 variant    = opt -passes=default<O0>  -> llc -O0 (pic, x86_64)
  O2 variant    = opt -passes=default<O2>  -> llc -O2 (pic, x86_64)
  host (both)   = identical Step 16 host source, identical g++
                  -std=c++20 -O2 flags, identical --wrap link flags;
                  only the linked generated-coroutine object differs.
                  Host level is a fixed background constant, not the
                  treatment (O0 object + O2 host alone would not be a
                  coroutine comparison and is not claimed as one).
Supplementary (labelled, NOT executed): cross llc levels on each IR.

Each host run: warmup=20 then measured=100 successful direct reads of
the same fixture (seed=67, offset 0) through the generated coroutine.
Frame allocations are classified in-host (wrapped malloc during the
ramp whose pointer equals the returned handle; see host.cpp). The
runner independently recomputes the measured numerator/denominator
from the per-iteration events and cross-checks the host summary.
Exit 0 iff every check in all three runs passes."""
import collections, datetime, hashlib, os, re, statistics, struct, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step16"
HOST_SRC = STEP + "/src/host.cpp"
POST = WT + "/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
PRE = WT + "/.pdca/issue-104-105/rv1/step9/ir/pre-lowering.ll"
GEN = WT + "/.pdca/issue-104-105/rv1/step9/src/gen.cpp"
OBJ10 = WT + "/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o"
HOST15 = WT + "/.pdca/issue-104-105/rv1/step15/src/host.cpp"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step16-boundary.md"
EXPECTED_HEAD = "978340b2195bb5cee1ff4d907aa5d6066cce2027"
EXPECTED_POST_SHA = "7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
EXPECTED_GEN_SHA = "8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
EXPECTED_OBJ10_SHA = "c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
EXPECTED_HOST15_SHA = "d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
EXPECTED_PLAN_SHA = "f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39"
EXPECTED = b"libuv-host-step2-ok\n"
SEED = EXPECTED[0] - 41
WARMUP, MEASURED = 20, 100
HOME = os.path.expanduser("~")
L = HOME + "/.local/llvm-14/usr/lib/llvm-14"
BIN = L + "/bin"
LD = L + "/lib:" + HOME + "/.local/llvm-14/usr/lib/x86_64-linux-gnu"

def sha(p):
    try: return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def sz(p):
    try: return os.path.getsize(p)
    except FileNotFoundError: return -1
def run_cmd(argv, env_ld=False, timeout=120):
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
    events = {}
    order = []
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
        m = re.match(r"^([A-Z_]+)=(.*)$", ln.strip())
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
            else:
                buf.append(ln)
    if cur is not None: bodies[cur] = buf
    return bodies
def ir_features(path):
    t = open(path).read() if os.path.exists(path) else ""
    lines = t.splitlines()
    bodies = function_bodies(lines)
    defines = [ln.strip() for ln in lines if ln.startswith("define")]
    # Resolve malloc size argument through a preceding SSA definition.
    defs = {}
    for ln in lines:
        m = re.search(r"(%[\w.$-]+) = (?:\w+ )?(zext|add|trunc|.*)?", ln)
        if m: defs[m.group(1)] = ln.strip()
    malloc_args = []
    for ln in lines:
        if ln.strip().startswith("declare"): continue
        m = re.search(r"@malloc\(i64 ([^)]+)\)", ln)
        if m and ("call" in ln):
            a = m.group(1).strip()
            if a in defs:
                mz = re.search(r"zext i32 (\d+)", defs[a])
                malloc_args.append((a, int(mz.group(1)) if mz else defs[a]))
            else:
                try: malloc_args.append((a, int(a)))
                except ValueError: malloc_args.append((a, a))
    def body_count(fname, pred):
        return sum(1 for ln in bodies.get(fname, []) if pred(ln))
    ramp = bodies.get("suspend_read", [])
    resume = bodies.get("suspend_read.resume", [])
    coro_calls = sum(1 for ln in lines if not ln.strip().startswith("declare")
                     and re.search(r"(call|invoke)[^;]*@llvm\.coro\.", ln))
    return {
        "bytes": len(t.encode()), "sha256": sha(path),
        "target_triple": next((ln.strip() for ln in lines if ln.startswith("target triple")), ""),
        "datalayout": next((ln.strip() for ln in lines if ln.startswith("target datalayout")), ""),
        "frame_type": next((ln.strip() for ln in lines if ".Frame = type" in ln), ""),
        "defines": defines,
        "define_names": sorted(bodies.keys()),
        "has_resume": "suspend_read.resume" in bodies,
        "has_destroy": "suspend_read.destroy" in bodies,
        "has_cleanup": "suspend_read.cleanup" in bodies,
        "has_resumers": any(ln.startswith("@suspend_read.resumers") for ln in lines),
        "has_devirt_trigger": any("@coro.devirt.trigger" in ln and ln.startswith("define") for ln in lines),
        "presplit_attrs": sum(1 for ln in lines if "coroutine.presplit" in ln),
        "coro_body_calls": coro_calls,
        "malloc_calls_resolved": malloc_args,
        "ramp_frame_stores": body_count("suspend_read", lambda ln: ln.strip().startswith(("store ",)) and "getelementptr" not in ln and "%" in ln),
        "ramp_spill_stores": sum(1 for ln in ramp if ".spill.addr" in ln and ln.strip().startswith("store ")),
        "ramp_all_stores": sum(1 for ln in ramp if ln.strip().startswith(("store ", "tail call void"))),
        "resume_reload_lines": sum(1 for ln in resume if ".reload" in ln),
        "resume_seed_reload": any("i32* %.reload" in ln or ".reload.addr" in ln for ln in resume),
        "adapter_calls_in_resume": body_count("suspend_read.resume", lambda ln: "@adapter_" in ln),
        "free_call_lines": [ln.strip() for ln in lines if "@free(" in ln and not ln.strip().startswith("declare")],
    }
def parse_nm_sizes(out):
    syms = {}
    for ln in out.splitlines():
        m = re.match(r"^([0-9a-f]+)\s+([0-9a-f]+)\s+([Tt])\s+(\S+)\s*$", ln.strip())
        if m: syms[m.group(4)] = (int(m.group(1), 16), int(m.group(2), 16))
        else:
            m2 = re.match(r"^([0-9a-f]+)\s+([Tt])\s+(\S+)\s*$", ln.strip())
            if m2: syms[m2.group(3)] = (int(m2.group(1), 16), -1)
    return syms
def elf_text(path):
    """Return (.text size, .text sha256, section dict) via independent ELF parse."""
    try: data = open(path, "rb").read()
    except FileNotFoundError: return (-1, "MISSING", {})
    if len(data) < 64 or data[:4] != b"\x7fELF": return (-1, "NOTELF", {})
    is64 = data[4] == 2; endian = "<" if data[5] == 1 else ">"
    if is64:
        e_shoff = struct.unpack_from(endian + "Q", data, 0x28)[0]  # ELF64 e_shoff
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
    inputs = {p: sha(p) for p in (POST, PRE, GEN, OBJ10, HOST15, HOST_SRC, PLAN)}
    check("accepted_post_ir_sha", inputs[POST] == EXPECTED_POST_SHA, inputs[POST])
    check("accepted_gen_sha", inputs[GEN] == EXPECTED_GEN_SHA, inputs[GEN])
    check("accepted_obj10_sha", inputs[OBJ10] == EXPECTED_OBJ10_SHA, inputs[OBJ10])
    check("accepted_host15_sha", inputs[HOST15] == EXPECTED_HOST15_SHA, inputs[HOST15])
    check("plan_sha", inputs[PLAN] == EXPECTED_PLAN_SHA, inputs[PLAN])
    check("fixture", len(EXPECTED) == 20 and (SEED + 41) % 256 == EXPECTED[0], f"seed={SEED} len={len(EXPECTED)}")
    rc_gpp, out_gpp, _, _ = rec("g++ --version", ["g++", "--version"], timeout=30)
    rc_uname, out_uname, _, _ = rec("uname -m", ["uname", "-m"], timeout=30)
    rc_top, out_top, _, _ = rec("git top", ["git", "rev-parse", "--show-toplevel"], timeout=30)
    rc_head, out_head, _, _ = rec("git head", ["git", "rev-parse", "HEAD"], timeout=30)
    rc_br, out_br, _, _ = rec("git branch", ["git", "branch", "--show-current"], timeout=30)
    check("git_binding", rc_top == 0 and out_top.strip() == WT and rc_head == 0 and out_head.strip() == EXPECTED_HEAD and out_br.strip() == "experiment/104-105-native-async", f"{out_top.strip()} {out_head.strip()} {out_br.strip()}")
    ver = {}
    for nm in ("llvm-config", "opt", "llc"):
        rc, o, e, _ = rec(f"{nm} --version", [os.path.join(BIN, nm), "--version"], True, 60)
        ver[nm] = (rc, o.splitlines()[0] if o.strip() else e.strip())
        check(f"kit_{nm}_version_exit0", rc == 0, ver[nm][1])
    post_feat = ir_features(POST)
    variants = {}
    # ---- IR optimization variants (treatment, IR stage) ----
    for vname, passes in [("o0", "default<O0>"), ("o2", "default<O2>")]:
        irp = os.path.join(bdir, f"{vname}.ll")
        rc, o, e, to = rec(f"opt {vname}", [os.path.join(BIN, "opt"), f"-passes={passes}", "-S", POST, "-o", irp], True, 180)
        vrc, vo, ve, _ = rec(f"opt verify {vname}", [os.path.join(BIN, "opt"), "-passes=verify", "-S", irp, "-o", "/dev/null"], True, 60)
        feat = ir_features(irp)
        variants[vname] = {"ir": irp, "opt_exit": rc, "verify_exit": vrc, "feat": feat, "llc_level": "-O0" if vname == "o0" else "-O2"}
        check(f"{vname}_opt_exit0", rc == 0 and not to, f"exit={rc}")
        check(f"{vname}_ir_verify_exit0", vrc == 0, f"exit={vrc}")
        check(f"{vname}_ir_lowered_shape", feat["has_resume"] and feat["has_destroy"] and feat["presplit_attrs"] == 0 and feat["coro_body_calls"] == 0, f"resume={feat['has_resume']} destroy={feat['has_destroy']} coro_body_calls={feat['coro_body_calls']}")
        check(f"{vname}_ir_target_same", feat["target_triple"] == post_feat["target_triple"] and feat["datalayout"] == post_feat["datalayout"], feat["target_triple"])
        check(f"{vname}_ir_frame_type_same_as_post", feat["frame_type"] == post_feat["frame_type"] and feat["frame_type"] != "", feat["frame_type"])
        check(f"{vname}_ir_malloc40", any(x[1] == 40 for x in feat["malloc_calls_resolved"]), repr(feat["malloc_calls_resolved"]))
        check(f"{vname}_ir_spills_retained", feat["resume_seed_reload"] and feat["resume_reload_lines"] >= 1, f"reload_lines={feat['resume_reload_lines']}")
    # ---- object emission (treatment, codegen stage at same level) ----
    for vname in ("o0", "o2"):
        v = variants[vname]
        objp = os.path.join(bdir, f"{vname}.o")
        rc, o, e, to = rec(f"llc {vname}", [os.path.join(BIN, "llc"), "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-relocation-model=pic", v["llc_level"], v["ir"], "-o", objp], True, 180)
        v["obj"] = objp; v["llc_exit"] = rc
        check(f"{vname}_llc_exit0", rc == 0 and not to and sz(objp) > 0, f"exit={rc}")
        # supplementary cross-level object (labelled, not executed)
        cross_lvl = "-O2" if vname == "o0" else "-O0"
        cobj = os.path.join(bdir, f"{vname}-cross{ cross_lvl}.o")
        crc, co, ce, _ = rec(f"llc supplementary cross {vname} {cross_lvl}", [os.path.join(BIN, "llc"), "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-relocation-model=pic", cross_lvl, v["ir"], "-o", cobj], True, 180)
        v["cross_obj"] = cobj; v["cross_exit"] = crc; v["cross_size"] = sz(cobj); v["cross_sha"] = sha(cobj)
        check(f"{vname}_supplementary_cross_llc_exit0", crc == 0, f"exit={crc} size={sz(cobj)} (supplementary, not executed)")
        # inspections
        nm_s = {}; insp = {}
        for lbl, args in [("nm_g", ["-g", "--defined-only"]), ("nm_u", ["-u"]), ("nm_S", ["-S"]), ("readobj_sections", None), ("objdump_d", None), ("llvm_size", None)]:
            if lbl == "readobj_sections":
                argv = [os.path.join(BIN, "llvm-readobj"), "--sections", objp]
            elif lbl == "objdump_d":
                argv = [os.path.join(BIN, "llvm-objdump"), "-d", objp]
            elif lbl == "llvm_size":
                argv = [os.path.join(BIN, "llvm-size"), objp]
            else:
                argv = [os.path.join(BIN, "llvm-nm")] + args + [objp]
            rc2, o2, e2, _ = rec(f"{vname} inspect {lbl}", argv, True, 120)
            insp[lbl] = (rc2, o2, e2)
            check(f"{vname}_inspect_{lbl}_exit0", rc2 == 0, f"exit={rc2}")
            if lbl == "nm_S": nm_s = parse_nm_sizes(o2)
            if lbl == "nm_u": v["nm_u_out"] = o2
            if lbl == "nm_g": v["nm_g_out"] = o2
        v["obj_insp"] = insp; v["syms"] = nm_s
        text_size, text_sha, sects = elf_text(objp)
        v["obj_sha"] = sha(objp); v["obj_size"] = sz(objp)
        v["text_size"] = text_size; v["text_sha"] = text_sha; v["sections"] = {k: val[1] for k, val in sects.items()}
        coro_scope = sum(nm_s.get(s, (0, 0))[1] for s in ("suspend_read", "suspend_read.resume", "suspend_read.destroy", "suspend_read.cleanup"))
        module_scope = coro_scope + sum(nm_s.get(s, (0, 0))[1] for s in ("adapter_coro_done", "adapter_resume_or_destroy"))
        v["coro_symbol_bytes"] = coro_scope; v["module_symbol_bytes"] = module_scope
        check(f"{vname}_obj_defines_ramp_resume_destroy", all(s in nm_s for s in ("suspend_read", "suspend_read.resume", "suspend_read.destroy")), repr(sorted(nm_s.keys())))
        check(f"{vname}_obj_undefined_malloc_free", "malloc" in v.get("nm_u_out", "") and "free" in v.get("nm_u_out", ""), "")
        check(f"{vname}_obj_text_parsed", text_size > 0, f"text_size={text_size} sha={text_sha}")
    # ---- host builds (host flags identical; only object differs) ----
    for vname in ("o0", "o2"):
        v = variants[vname]
        exe = os.path.join(bdir, f"host-{vname}")
        argv = ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror", HOST_SRC, v["obj"], "-o", exe, "-luv", "-Wl,--wrap,malloc", "-Wl,--wrap,free"]
        rc, o, e, to = rec(f"build host {vname}", argv, timeout=180)
        v["exe"] = exe; v["exe_sha"] = sha(exe); v["exe_size"] = sz(exe); v["build_argv"] = argv; v["build_exit"] = rc
        check(f"{vname}_host_build_exit0", rc == 0 and not to and sz(exe) > 0, f"exit={rc}")
        rc2, o2, e2, _ = rec(f"exe nm {vname}", [os.path.join(BIN, "llvm-nm"), "-g", "-S", "--defined-only", exe], True, 120)
        v["exe_nm_exit"] = rc2; v["exe_syms"] = parse_nm_sizes(o2); v["exe_nm_out"] = o2
        check(f"{vname}_exe_nm_exit0", rc2 == 0, f"exit={rc2}")
        for sym in ("suspend_read", "adapter_coro_done", "adapter_resume_or_destroy", "__wrap_malloc", "__wrap_free"):
            check(f"{vname}_exe_defines_{sym}", sym in v["exe_syms"], sym)
    check("host_build_argv_identical_except_obj_exe",
          [x.replace(variants["o0"]["obj"], "OBJ").replace(variants["o0"]["exe"], "EXE") for x in variants["o0"]["build_argv"]] ==
          [x.replace(variants["o2"]["obj"], "OBJ").replace(variants["o2"]["exe"], "EXE") for x in variants["o2"]["build_argv"]], "")
    # ---- executions (identical workload) ----
    for vname in ("o0", "o2"):
        v = variants[vname]
        argv = [v["exe"], fixture, str(SEED), str(WARMUP), str(MEASURED)]
        rc, out, err, to = rec(f"host run {vname}", argv, timeout=180)
        v["run_argv"] = argv; v["run_exit"] = rc; v["run_out"] = out; v["run_err"] = err; v["run_timeout"] = to
        evs, order = parse_events(out); kv = parse_kv(out)
        v["ev"] = evs; v["kv"] = kv
        def cc(name, ok, detail=""): check(f"{vname}_{name}", ok, detail)
        cc("run_exit0", rc == 0 and not to, f"exit={rc} timeout={to}")
        cc("result_ok", kv.get("RESULT") == "OK" and kv.get("MODE") == "direct_generated_coroutine_repeated_reads", kv.get("RESULT", ""))
        cc("summary_counts", kv.get("SUCCESSFUL_WARMUP_READS") == str(WARMUP) and kv.get("SUCCESSFUL_MEASURED_READS") == str(MEASURED) and kv.get("ITERATIONS_COMPLETED") == str(WARMUP + MEASURED) and kv.get("LOOP_OK") == "1" and kv.get("READS_OK") == "1", repr({k: kv.get(k) for k in ("SUCCESSFUL_WARMUP_READS", "SUCCESSFUL_MEASURED_READS", "ITERATIONS_COMPLETED")}))
        total_iters = WARMUP + MEASURED
        for ename, expect in [("iteration_begin", total_iters), ("iteration_complete", total_iters), ("frame_allocation_classified", total_iters), ("frame_free_classified", total_iters), ("suspend_read_returned", total_iters), ("adapter_submit_read_returned", total_iters), ("read_callback", total_iters), ("resume_begin", total_iters), ("resume_end", total_iters), ("destroy_begin", total_iters), ("adapter_store_result_valid", total_iters), ("adapter_outcome_tag_call", total_iters)]:
            cc(f"event_{ename}_count", len(evs.get(ename, [])) == expect, f"{len(evs.get(ename, []))} vs {expect}")
        cc("submit_real_libuv", all(d.get("rc") == "0" and d.get("source") == "LIBUV" and d.get("libuv_called") == "1" and d.get("offset") == "0" for d in evs.get("adapter_submit_read_returned", [])), "")
        cc("ramp_direct_pending", all(d.get("done") == "0" and d.get("direct_call") == "1" and d.get("handle_ptr") not in (None, "", "(nil)", "0x0") for d in evs.get("suspend_read_returned", [])), "")
        cc("store_true_all", all(d.get("value") == "1" for d in evs.get("adapter_store_result_valid", [])), "")
        cc("read_callback_result20_all", all(d.get("result") == "20" for d in evs.get("read_callback", [])), "")
        ic = evs.get("iteration_complete", [])
        cc("iterations_all_ok", all(d.get("ok") == "1" and d.get("successful") == "1" and d.get("read_n") == "20" and d.get("copied_count") == "20" and d.get("result_valid") == "1" and d.get("resume_count") == "1" and d.get("destroy_count") == "1" for d in ic), "")
        cc("iteration_phases", [d.get("phase") for d in sorted(ic, key=lambda d: iv(d, "iteration"))] == ["warmup"] * WARMUP + ["measured"] * MEASURED, "")
        fa = evs.get("frame_allocation_classified", [])
        meas_fa = [d for d in fa if d.get("phase") == "measured"]
        meas_ok_iter = [d for d in ic if d.get("phase") == "measured" and d.get("successful") == "1"]
        recomputed_alloc = sum(iv(d, "matched") for d in meas_fa)
        recomputed_bytes = sum(iv(d, "requested_size") for d in meas_fa if iv(d, "matched") > 0)
        v["recomputed_alloc"] = recomputed_alloc; v["recomputed_bytes"] = recomputed_bytes; v["denominator"] = len(meas_ok_iter)
        v["alloc_sizes_counter"] = dict(collections.Counter(str(d.get("requested_size")) for d in meas_fa if iv(d, "matched") > 0))
        cc("frame_alloc_all_matched40", all(iv(d, "matched") == 1 and iv(d, "requested_size") == 40 and iv(d, "candidate_overflow") == 0 for d in fa), "")
        cc("frame_alloc_recomputed_matches_summary", len(meas_ok_iter) == MEASURED and kv.get("MEASURED_FRAME_ALLOCATIONS") == str(recomputed_alloc) and kv.get("MEASURED_FRAME_ALLOCATED_BYTES") == str(recomputed_bytes) and kv.get("FRAME_ALLOC_PER_SUCCESSFUL_READ_DEN") == str(MEASURED), f"recomputed alloc={recomputed_alloc} bytes={recomputed_bytes} den={len(meas_ok_iter)}")
        # snapshot cross-check: total classified from events minus snapshot == measured
        snap = evs.get("measurement_snapshot", [{}])[0] if evs.get("measurement_snapshot") else {}
        total_alloc_events = sum(iv(d, "matched") for d in fa)
        cc("snapshot_delta_matches", len(evs.get("measurement_snapshot", [])) == 1 and iv(snap, "frame_alloc_calls") == total_alloc_events - recomputed_alloc and iv(snap, "iteration") == WARMUP, f"snap={snap} total_events={total_alloc_events}")
        cc("frame_free_balance", all(iv(d, "matched") >= 0 for d in evs.get("frame_free_classified", [])) and kv.get("MEASURED_FRAME_FREE_MATCHED") is not None, f"measured_free={kv.get('MEASURED_FRAME_FREE_MATCHED')}")
        # matched_caller offset inside suspend_read (runtime ptr from HOST_START)
        m = re.search(r"suspend_read_ptr=(0x[0-9a-f]+)", out)
        sruntime = int(m.group(1), 16) if m else -1
        ssym = v["exe_syms"].get("suspend_read", (0, -1))
        offsets = []
        for d in fa:
            try: offsets.append(int(d.get("matched_caller", "0"), 16) - sruntime)
            except ValueError: offsets.append(-999)
        v["caller_offsets"] = sorted(set(offsets)); v["sruntime"] = sruntime; v["ssym"] = ssym
        cc("matched_caller_inside_suspend_read", sruntime > 0 and ssym[1] > 0 and offsets and all(0 <= x < ssym[1] for x in offsets), f"offsets={sorted(set(offsets))} sym_size={ssym[1]}")
        # per-iteration event ordering for a sample chain (first warmup + first measured)
        seqs = [iv(d, "iteration") for d in fa]
        cc("frame_events_iteration_order", seqs == list(range(total_iters)), "")
    # ---- cross-variant comparison checks (no thresholds) ----
    f0, f2 = variants["o0"]["feat"], variants["o2"]["feat"]
    check("cross_ir_frame_type_identical", f0["frame_type"] == f2["frame_type"], f0["frame_type"])
    check("cross_ir_both_lowered_no_coro_body_calls", f0["coro_body_calls"] == 0 and f2["coro_body_calls"] == 0 and f0["has_resume"] and f2["has_resume"], "")
    check("cross_run_argv_identical_except_exe", [variants["o0"]["run_argv"][1:]] == [variants["o2"]["run_argv"][1:]], "")
    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    result = "PASS" if not failed else "FAIL"
    ended = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = os.path.join(STEP, "logs", f"run-step16-run-{run_id}.log")
    with open(log, "w") as fh:
        fh.write(f"# Step 16 run {run_id}: O0/O2 direct generated-coroutine pair (opt IR level + llc level; host identical)\n")
        fh.write(f"run_id=step16-run-{run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"treatment=O0: opt -passes=default<O0> + llc -O0 | O2: opt -passes=default<O2> + llc -O2 | common input accepted post-lowering IR (generator CoroEarly/Split/Elide/Cleanup already applied) | host g++ -O2 identical both variants (background constant, not treatment)\n")
        fh.write(f"worktree={WT} LD_LIBRARY_PATH={LD} L={L}\n")
        fh.write("input_sha256:\n")
        for p, d in inputs.items(): fh.write(f"  {p} sha256={d}\n")
        fh.write(f"post_features={post_feat!r}\n")
        fh.write(f"fixture={fixture} len={len(EXPECTED)} sha256={sha(fixture)} hex={EXPECTED.hex()} seed={SEED} warmup={WARMUP} measured={MEASURED}\n")
        fh.write(f"versions={ver!r} uname={out_uname.strip()!r} gpp_first={(out_gpp.splitlines()[0] if out_gpp else '')!r}\n")
        for vname in ("o0", "o2"):
            v = variants[vname]
            fh.write(f"\n## variant {vname}\n")
            fh.write(f"ir={v['ir']} sha256={v['feat']['sha256']} size={v['feat']['bytes']} opt_exit={v['opt_exit']} verify_exit={v['verify_exit']} llc_level={v['llc_level']}\n")
            fh.write(f"ir_features={v['feat']!r}\n")
            fh.write(f"obj={v['obj']} sha256={v['obj_sha']} size={v['obj_size']} llc_exit={v['llc_exit']} text_size={v['text_size']} text_sha256={v['text_sha']} coro_symbol_bytes={v['coro_symbol_bytes']} module_symbol_bytes={v['module_symbol_bytes']} sections={v['sections']!r}\n")
            fh.write(f"symbols_nm_S={v['syms']!r}\n")
            fh.write(f"supplementary_cross_obj={v.get('cross_obj')} sha256={v.get('cross_sha')} size={v.get('cross_size')} exit={v.get('cross_exit')} (not executed)\n")
            fh.write(f"exe={v['exe']} sha256={v['exe_sha']} size={v['exe_size']} build_exit={v['build_exit']}\n")
            fh.write(f"run_argv={v['run_argv']!r} exit={v['run_exit']} timeout={v['run_timeout']}\n")
            fh.write(f"recomputed_measured_frame_allocations={v['recomputed_alloc']} recomputed_measured_frame_bytes={v['recomputed_bytes']} denominator_successful_measured={v['denominator']} alloc_size_counter={v['alloc_sizes_counter']!r} caller_offsets={v['caller_offsets']!r} suspend_read_runtime_ptr={v['sruntime']:#x} suspend_read_sym={v['ssym']!r} frame_free_measured_summary={v['kv'].get('MEASURED_FRAME_FREE_MATCHED')}\n")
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
    for vname in ("o0", "o2"):
        v = variants[vname]
        print(f"  {vname}: ir={v['feat']['bytes']}B obj={v['obj_size']}B text={v['text_size']}B coro_sym={v['coro_symbol_bytes']}B mod_sym={v['module_symbol_bytes']}B alloc/read={v['recomputed_alloc']}/{v['denominator']} bytes={v['recomputed_bytes']} sizes={v['alloc_sizes_counter']}")
    return result == "PASS"

def main():
    ok = True
    for rid in ("001", "002", "003"):
        ok = one_run(rid) and ok
    print("ALL_RUNS_" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
