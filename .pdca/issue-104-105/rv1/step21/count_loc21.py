#!/usr/bin/env python3
"""Step 21 (104-LOC-1): reproducible handwritten LOC counting.

Unit (boundary PLAN): physical non-empty code line; comment-only lines
excluded. A line counts as code iff it contains at least one
non-whitespace character outside any // or /* */ comment (string/char
literals are scanned so comment markers inside them are not comments).
Blank = whitespace only. Comment-only = non-blank with no code char.

Pinned accepted configuration: Step 17 O0/direct/small successful real
read. Headline sources (counted once each, whole accepted files):
  generator: .pdca/issue-104-105/rv1/step17/src/gen17.cpp
  glue:      .pdca/issue-104-105/rv1/step17/src/host.cpp
Everything else is excluded from the headline totals and shown
separately (predecessor/successor hosts, probes, python helpers,
emitted IR / objects / executables). No product build/test is run.
Writes logs/count-loc21.log and loc-manifest21.json under step21/.
"""
import hashlib, json, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step21"
LOG=STEP+"/logs/count-loc21.log"
MAN=STEP+"/loc-manifest21.json"
HEAD="7980b0696388473d53adccffede357255027e049"
PINS={
 ".pdca/issue-104-105/rv1/plan-step21-boundary.md":"37932025858f803ea59fe223e7e3494f59f6c5d54a5d9c1a6f6a099ae604aa59",
 ".pdca/issue-104-105/rv1/step17/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 ".pdca/issue-104-105/rv1/step17/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
 ".pdca/issue-104-105/rv1/step17/ir/pre-lowering.ll":"a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a",
 ".pdca/issue-104-105/rv1/step17/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 ".pdca/issue-104-105/rv1/step17/build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 ".pdca/issue-104-105/rv1/step17/build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
}
GEN=".pdca/issue-104-105/rv1/step17/src/gen17.cpp"
HOST=".pdca/issue-104-105/rv1/step17/src/host.cpp"
# excluded/shown C/C++ sources (same counting rule, NOT in headline)
EXCLUDED_C=[
 (".pdca/issue-104-105/rv1/step20/src/host20.cpp","step20 measurement successor host (alloc marks host for same O0/direct/small cell)"),
 (".pdca/issue-104-105/rv1/step20/src/alloctrace.c","step20 LD_PRELOAD allocation interposer probe"),
 (".pdca/issue-104-105/rv1/step20/probes/worker_probe.cpp","step20 worker positive-control probe"),
 (".pdca/issue-104-105/rv1/step18/src/host.cpp","step18 hook timing host (no libuv, no uv_fs_read)"),
 (".pdca/issue-104-105/rv1/step19/src/host.cpp","step19 hook stack host (no libuv)"),
 (".pdca/issue-104-105/rv1/step15/src/host.cpp","step15 native-hook predecessor host (hook modes + real modes in one file)"),
 (".pdca/issue-104-105/rv1/step9/src/gen.cpp","step9 predecessor generator (minimal single-target)"),
 (".pdca/issue-104-105/rv1/step11/src/host.cpp","step11 predecessor real-read host (first generated-coroutine run)"),
]
# python helpers: scale only (physical / nonblank / not-#-only), excluded
EXCLUDED_PY=[
 ".pdca/issue-104-105/rv1/step17/run_matrix.py",
 ".pdca/issue-104-105/rv1/step17/run_gen.py",
 ".pdca/issue-104-105/rv1/step17/verify_step17.py",
 ".pdca/issue-104-105/rv1/step17/probe_wrongseed.py",
]
EMITTED=[
 ".pdca/issue-104-105/rv1/step17/ir/pre-lowering.ll",
 ".pdca/issue-104-105/rv1/step17/ir/post-lowering.ll",
 ".pdca/issue-104-105/rv1/step17/build/run-001/o0.ll",
 ".pdca/issue-104-105/rv1/step17/build/run-001/o2.ll",
 ".pdca/issue-104-105/rv1/step17/build/run-001/o0.o",
 ".pdca/issue-104-105/rv1/step17/build/run-001/o2.o",
 ".pdca/issue-104-105/rv1/step17/build/run-001/host-o0",
]

def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def read_lines(rel):
    with open(WT+"/"+rel, encoding="utf-8", errors="strict") as fh:
        return fh.read().splitlines()

def classify(lines):
    """Return per-line classes: 'blank'|'comment'|'code'. Scanner handles
    //, /* */ across lines, and "..." / '...' literals within a line."""
    out=[]; in_block=False
    for raw in lines:
        if raw.strip()=="":
            out.append("blank"); continue
        code=False; i=0; n=len(raw)
        while i<n:
            if in_block:
                j=raw.find("*/", i)
                if j<0: i=n; break
                in_block=False; i=j+2; continue
            c=raw[i]
            if c=="/" and i+1<n and raw[i+1]=="/":
                break
            if c=="/" and i+1<n and raw[i+1]=="*":
                in_block=True; i+=2; continue
            if c=='"' or c=="'":
                code=True; q=c; i+=1
                while i<n:
                    if raw[i]=="\\": i+=2; continue
                    if raw[i]==q: i+=1; break
                    i+=1
                continue
            if not c.isspace(): code=True
            i+=1
        out.append("code" if code else "comment")
    return out

def counts(lines, classes):
    return {"physical": len(lines),
            "blank": classes.count("blank"),
            "comment_only": classes.count("comment"),
            "code": classes.count("code")}

def naive_pinned(lines):
    """Second method for the two pinned files (verified: no /* */ and no
    raw strings in them; // inside a string literal would still leave a
    non-//-prefixed line counted as code by both methods)."""
    out=[]
    for raw in lines:
        s=raw.strip()
        if s=="": out.append("blank")
        elif s.startswith("//"): out.append("comment")
        else: out.append("code")
    return out

def find_anchor(lines, needle, start=0):
    for i in range(start, len(lines)):
        if needle in lines[i]: return i  # 0-based
    raise AssertionError("anchor not found: "+needle)

def partition(lines, classes, spec):
    """spec: list of (label, anchor-needle-or-None-for-start). Ranges are
    [anchor_i, next_anchor_i) in 0-based line indices; last to EOF."""
    idx=[]
    for label, needle in spec:
        idx.append(0 if needle is None else find_anchor(lines, needle))
    assert idx==sorted(idx) and idx[0]==0, idx
    parts=[]
    for k,(label,_) in enumerate(spec):
        a=idx[k]; b=idx[k+1] if k+1<len(idx) else len(lines)
        sub=classes[a:b]
        parts.append({"range":label, "lines_1based":[a+1,b],
                      "physical":b-a, "code":sub.count("code"),
                      "comment_only":sub.count("comment"), "blank":sub.count("blank")})
    return parts

def py_scale(rel):
    lines=read_lines(rel)
    nonblank=[l for l in lines if l.strip()]
    noncomment=[l for l in nonblank if not l.strip().startswith("#")]
    return {"path":rel, "sha256":sha(WT+"/"+rel), "bytes":os.path.getsize(WT+"/"+rel),
            "physical":len(lines), "nonblank":len(nonblank), "nonblank_non_hash_only":len(noncomment)}

def same_hash_copies(rel):
    """All files under rv1/ with same size+sha256 as pinned file (dedup scan)."""
    target=WT+"/"+rel; tsize=os.path.getsize(target); th=sha(target); hits=[]
    root=WT+"/.pdca/issue-104-105/rv1"
    for dp,_,fns in os.walk(root):
        for fn in fns:
            p=os.path.join(dp,fn)
            try:
                if os.path.getsize(p)==tsize and sha(p)==th:
                    hits.append(os.path.relpath(p,WT))
            except OSError:
                pass
    return sorted(hits)

def main():
    rec=[]; checks=[]
    def w(s=""): rec.append(s)
    def chk(name, cond, detail=""):
        checks.append(cond)
        w(f"{'PASS' if cond else 'FAIL'} {name} {detail}".rstrip())
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True)
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True)
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True)
    w("# Step 21 handwritten LOC count (104-LOC-1)")
    w(f"git_toplevel={top.stdout.strip()!r} exit={top.returncode}")
    w(f"git_head={head.stdout.strip()} exit={head.returncode} branch={br.stdout.strip()!r} exit={br.returncode}")
    chk("root", top.returncode==0 and top.stdout.strip()==WT)
    chk("head_branch", head.stdout.strip()==HEAD and br.stdout.strip()=="experiment/104-105-native-async")
    man={"pins":{},"headline":{},"partitions":{},"excluded_c":[],"excluded_py":[],"emitted":[],"dedup":{},"auxiliary":{},"byte_identity":[]}
    for rel,h in PINS.items():
        got=sha(WT+"/"+rel)
        man["pins"][rel]={"sha256":got,"expected":h,"bytes":os.path.getsize(WT+"/"+rel)}
        chk("pin "+rel, got==h, f"sha256={got} bytes={os.path.getsize(WT+'/'+rel)}")
    # headline files
    for role, rel in (("ir_generator",GEN),("runtime_glue",HOST)):
        lines=read_lines(rel); classes=classify(lines); c=counts(lines,classes)
        naive=naive_pinned(lines)
        man["headline"][role]={"path":rel,"sha256":sha(WT+"/"+rel),"bytes":os.path.getsize(WT+"/"+rel),**c}
        chk(f"headline_{role}_second_method_agrees", naive==classes,
            f"code={c['code']} comment_only={c['comment_only']} blank={c['blank']} physical={c['physical']}")
        chk(f"headline_{role}_sum", c["blank"]+c["comment_only"]+c["code"]==c["physical"])
    # partitions (shown separately; sums must reproduce headline code counts)
    gl=read_lines(GEN); gc=classify(gl)
    gen_spec=[
      ("header_includes_main_setup_types", None),
      ("coroutine_intrinsics_and_adapter_declarations", "auto coroId = declCoro"),
      ("makeTarget_lambda_shared_with_large_conditional", "auto makeTarget ="),
      ("instantiate_small_and_large_targets", "Function *small = makeTarget"),
      ("makeDirect_caller_factory", "auto makeDirect ="),
      ("makeIndirect_caller_factory", "auto makeIndirect ="),
      ("direct_and_indirect_invocations", 'makeDirect("call_entry_direct_small"'),
      ("adapter_coro_done_and_resume_or_destroy_helpers", "caller/adapter-side helpers"),
      ("verify_print_lowering_tail", 'errs() << "STAGE module_built'),
    ]
    gp=partition(gl,gc,gen_spec); man["partitions"]["ir_generator"]=gp
    chk("gen_partition_covers_file", gp[0]["lines_1based"][0]==1 and gp[-1]["lines_1based"][1]==len(gl))
    chk("gen_partition_sums_to_headline", sum(p["code"] for p in gp)==man["headline"]["ir_generator"]["code"]==sum(p["physical"] for p in gp)-sum(p["comment_only"]+p["blank"] for p in gp))
    hl=read_lines(HOST); hc=classify(hl)
    host_spec=[
      ("header_includes_target_decls_resolve_target", None),
      ("wrap_malloc_free_measurement_accounting", 'extern "C" void *__real_malloc'),
      ("Op_state_struct", "struct Op {"),
      ("ev_cleanup_close_submitclose_helpers", "long ev(Op *op) { return"),
      ("start_iteration_definition", "void start_iteration(Op *op) {"),
      ("on_read_definition", "void on_read(uv_fs_t *req) {"),
      ("on_open_definition", "void on_open(uv_fs_t *req) {"),
      ("adapter_submit_read_definition", 'extern "C" int32_t adapter_submit_read'),
      ("adapter_cleanup_and_publish_helpers", 'extern "C" void adapter_cleanup_request_once'),
      ("adapter_outcome_live_store_helpers", 'extern "C" int32_t adapter_outcome_tag'),
      ("adapter_store_result_valid_definition", 'extern "C" void adapter_store_result_valid'),
      ("main_definition", "int main(int argc, char **argv) {"),
    ]
    hp=partition(hl,hc,host_spec); man["partitions"]["runtime_glue"]=hp
    chk("host_partition_covers_file", hp[0]["lines_1based"][0]==1 and hp[-1]["lines_1based"][1]==len(hl))
    chk("host_partition_sums_to_headline", sum(p["code"] for p in hp)==man["headline"]["runtime_glue"]["code"])
    # auxiliary marker counts (overlap partitions; NOT subtracted from headline)
    def marker_count(lines, classes, needles):
        n=0
        for l,c in zip(lines,classes):
            if c=="code" and any(x in l for x in needles): n+=1
        return n
    man["auxiliary"]["runtime_glue_tracing_call_lines"]={
        "note":"code lines containing ev(op) sequencing calls or std::printf; overlaps ranges; shown separately, not subtracted",
        "ev_op": marker_count(hl,hc,["ev(op)"]),
        "std_printf": marker_count(hl,hc,["std::printf"]),
        "ev_op_or_std_printf": marker_count(hl,hc,["ev(op)","std::printf"])}
    man["auxiliary"]["ir_generator_stream_lines"]={
        "note":"code lines writing errs()/outs() stage markers; inside headline generator count",
        "errs_or_outs": marker_count(gl,gc,["errs()","outs()"])}
    # excluded C/C++ (same rule)
    for rel,why in EXCLUDED_C:
        lines=read_lines(rel); classes=classify(lines); c=counts(lines,classes)
        e={"path":rel,"why":why,"sha256":sha(WT+"/"+rel),"bytes":os.path.getsize(WT+"/"+rel),**c}
        man["excluded_c"].append(e)
        chk("excluded_sum "+rel, c["blank"]+c["comment_only"]+c["code"]==c["physical"])
    for rel in EXCLUDED_PY:
        man["excluded_py"].append(py_scale(rel))
    # emitted IR / machine output (excluded; generated text shown for scale)
    for rel in EMITTED:
        p=WT+"/"+rel; data=open(p,"rb").read()
        entry={"path":rel,"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data)}
        if rel.endswith(".ll"):
            txt=data.decode("utf-8")
            ll=txt.splitlines()
            entry["physical_lines"]=len(ll)
            entry["nonblank_lines"]=sum(1 for l in ll if l.strip())
            entry["comment_only_semicolon_lines"]=sum(1 for l in ll if l.strip().startswith(";"))
        man["emitted"].append(entry)
    # dedup: identical copies of pinned sources under rv1/
    for role,rel in (("ir_generator",GEN),("runtime_glue",HOST)):
        hits=same_hash_copies(rel)
        man["dedup"][role]={"canonical":rel,"identical_copies_under_rv1":hits}
        chk(f"dedup_scan_{role}_canonical_present", rel in hits, f"copies={len(hits)}")
    # byte identity of emitted O0 ll/o across step17 runs and step20 runs (copies counted zero times)
    base_ll=sha(WT+"/.pdca/issue-104-105/rv1/step17/build/run-001/o0.ll")
    base_o=sha(WT+"/.pdca/issue-104-105/rv1/step17/build/run-001/o0.o")
    idents=[]
    for step in ("step17","step20"):
        for run in ("run-001","run-002","run-003"):
            for kind,base in (("o0.ll",base_ll),("o0.o",base_o)):
                p=f"{WT}/.pdca/issue-104-105/rv1/{step}/build/{run}/{kind}"
                if os.path.exists(p):
                    h=sha(p); idents.append({"path":f".pdca/issue-104-105/rv1/{step}/build/{run}/{kind}","sha256":h,"identical_to_step17_canonical":h==base})
    man["byte_identity"]=idents
    chk("o0_copies_byte_identical", all(x["identical_to_step17_canonical"] for x in idents) and len(idents)==12, f"checked={len(idents)}")
    # report
    w("\n## Headline totals (counted once each; whole pinned accepted files)")
    for role in ("ir_generator","runtime_glue"):
        d=man["headline"][role]
        w(f"{role}: path={d['path']} sha256={d['sha256']} bytes={d['bytes']} physical={d['physical']} blank={d['blank']} comment_only={d['comment_only']} CODE={d['code']}")
    w("\n## Partitions (shown separately; each partition sums to its headline code count)")
    for role,parts in man["partitions"].items():
        w(f"[{role}]")
        for p in parts: w(f"  {p['range']} lines={p['lines_1based']} physical={p['physical']} code={p['code']} comment_only={p['comment_only']} blank={p['blank']}")
    w(f"\nauxiliary={json.dumps(man['auxiliary'],sort_keys=True)}")
    w("\n## Excluded C/C++ (same rule; NOT in headline)")
    for e in man["excluded_c"]:
        w(f"  {e['path']} sha256={e['sha256']} physical={e['physical']} comment_only={e['comment_only']} blank={e['blank']} code={e['code']} -- {e['why']}")
    w("\n## Excluded python helpers (scale only: physical/nonblank/non-#-only; NOT in headline)")
    for e in man["excluded_py"]:
        w(f"  {e['path']} sha256={e['sha256']} bytes={e['bytes']} physical={e['physical']} nonblank={e['nonblank']} nonblank_non_hash_only={e['nonblank_non_hash_only']}")
    w("\n## Emitted IR / machine output (excluded from LOC; generated, shown for scale)")
    for e in man["emitted"]:
        w(f"  {e}")
    w("\n## Dedup scan (identical size+sha256 copies under rv1/)")
    for role,d in man["dedup"].items():
        w(f"  {role} canonical={d['canonical']} identical_copies={d['identical_copies_under_rv1']}")
    w("\n## O0 ll/o byte identity (step17+step20 runs vs step17 canonical; copies add 0 to LOC)")
    for x in idents: w(f"  {x}")
    passed=sum(1 for c in checks if c); total=len(checks)
    w(f"\nchecks {passed}/{total}")
    w(f"RESULT={'PASS' if passed==total else 'FAIL'}")
    w("note: no product build/test executed by this counter; pinned sources hash-checked in place.")
    os.makedirs(os.path.dirname(LOG),exist_ok=True)
    with open(LOG,"w") as fh: fh.write("\n".join(rec)+"\n")
    with open(MAN,"w") as fh: json.dump(man,fh,indent=1,sort_keys=True); fh.write("\n")
    print(f"count-loc checks={passed}/{total} gen_code={man['headline']['ir_generator']['code']} host_code={man['headline']['runtime_glue']['code']} log={LOG} manifest={MAN}")
    return 0 if passed==total else 1

if __name__=="__main__": sys.exit(main())
