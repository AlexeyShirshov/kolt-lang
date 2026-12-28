#!/usr/bin/env python3
"""Assemble Step 27 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step27"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step27-ready.md")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(text):
    lines=text.splitlines(keepends=True)
    start=next(i for i,l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end=len(lines)
    for j in range(start+1,len(lines)):
        if lines[j].startswith("## "): end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    if os.path.exists(OUT):
        print(f"HOLD: {OUT} already exists",file=sys.stderr); return 1
    section=extract(open(ACT_MD,encoding="utf-8").read())
    R=lambda *a: sha(os.path.join(*a))
    refs={
      "plan":R(ROOT,"plan-step27-boundary.md"),
      "obs":R(STEP,"observation-step27.md"),
      "do":R(STEP,"do-report-step27.md"),
      "verdict":R(STEP,"check-report-step27-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step27.md"),
      "ready":R(STEP,"check-receipt-step27-ready.md"),
      "packet":R(STEP,"check-packet-step27-pending-attestation.md"),
      "verify":R(STEP,"logs/verify-step27.log"),
      "compat":R(STEP,"logs/compat-step27.log"),
      "taskstart":R(STEP,"logs/task-start-compat-step27.log"),
      "metadata_compare":R(STEP,"logs/metadata-blob-compare.log"),
      "fastawait_summary":R(STEP,"logs/fastawait-summary.log"),
      "pending_summary":R(STEP,"logs/pending-control-summary.log"),
      "sensitivity":R(STEP,"logs/sensitivity-summary.log"),
      "unsupported":R(STEP,"logs/unsupported-summary.log"),
      "freeze_log":sha(ROOT+"/logs/external-checkpoint-copy-freeze-step27.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 27, N=27/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 27 only (fast-path await of an already-completed CLR Task slice of #105, opened by separate PLAN decision after accepted Step 26 Task-only slice); cycle N=27, plan revision r=1, attempt n=1/3 (CHECK accepted at first CHECK, no recheck, no corrective attempt); overlay pdca-dotnet inheriting pdca-coder; criteria 105-FAST-AWAIT-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step27-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step27-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=26→N=27 recorded by outgoing Step 26 writer ses_d476c309cffehcgp4mmVAYy3T3 before opening; Step 26 closed N=26/r=1/n=1/3 accepted Task-only slice only, #105 whole NOT accepted, opaque handle to pending Task returned ordinarily, value 35 read afterwards by managed observer not native await, campaign NOT done; historical STOP/campaign retrospective preserved).
- DO result (pinned): `observation-step27.md` sha256={refs['obs']}, `do-report-step27.md` sha256={refs['do']} — isolated compiler `compiler/kolt_fastawait_native.py` sha256 b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1 (documented multi-function subset; suspension capability inferred by fixpoint from `t.await()` and propagated caller-ward, no `suspend` marker in the canonical source; Task-only form non-suspending), actual .kolt `readValue`+`caller`+`obtainTask` → generated LLVM IR (`build/fastawait.ll` sha256 0555f97927f2e48c4afc88ea5b535c1270b693cdca1614f06d25674f032af34e; read_async -> is_completed -> completed branch result_i32+release -> `add seed,value` ordinary ret, pending branch trap+unreachable; NO llvm.coro intrinsics, x86_64-pc-linux-gnu) → `opt -passes=verify` exit 0 → `llc -O0` → gcc-linked `libfastawait.so` sha256 79618df418466e03e198eff2419146b60f5d675562f79bf5491221a2661dd244; native bridge forwards only registered callbacks; managed adapter (single `Reader.ReadAsync()` call site) roots each task behind an opaque i64 id with a strong `GCHandle`. Metadata inspector (System.Reflection.Metadata) over completed, pending and preserved Step 24 dlls: resolved identity equal (public static, 0 generic params, Task`1/System.Threading.Tasks/I4) in all three; completed raw blob byte-identical to Step 24, pending differs only in the assembly-local coded TypeRef row byte 14 vs 15 (`logs/metadata-blob-compare.log` sha256={refs['metadata_compare']}`). Five completed-fixture runs exit 0 (`logs/fastawait-summary.log` sha256={refs['fastawait_summary']}`: seed 7 x3, seed 0, seed 10) — task created inside the generated call already `completed=True/status=RanToCompletion/sameAsLast=True` BEFORE the single completed query and single extraction on the same handle/taskId; adapter re-checks completed before the single `.Result` read; bridge counts read/isCompleted/result/release=1/1/1/1, pending-trap=0; managed thread id unchanged (no forced switch); results 42/35/45 = runtime seed + 35 from the same task added in native IR; generated release exactly once, probe second ret=0 then Missing. Obtain control in the same module: bridges 1/0/0/0/0, Completed after return and after forced GC. Pending control on the same library (`logs/pending-control-summary.log` sha256={refs['pending_summary']}`): completed=False -> single query false -> `PENDING_UNSUPPORTED_BRIDGE exit_code=87` prompt exit, no extraction, no generated return (pending explicitly unsupported, no blocking fallback, no migration proven). Same-path sensitivity (`logs/sensitivity-summary.log` sha256={refs['sensitivity']}`): identical argv/paths/signatures/bridge/host, only bodies differ — call variant invocations=1/result=42 vs const variant invocations=0/result=42 with no BRIDGE_ENTER and all-false capability (CHECK noted the host mode also differed (`fastawait` vs `fastawait-nocall`), so it confirms compile sensitivity, not a single-variable runtime control). Integer slice through the new compiler: (7,5)/(0,0)=19/-7 (v1) and 51/11 (v2); Step 24/25/26 artifacts hash-checked unchanged. Eight unsupported/binding probes exit 1 `unsupported` with no output (`logs/unsupported-summary.log` sha256={refs['unsupported']}`). Verifier 90/90 PASS (`logs/verify-step27.log` sha256={refs['verify']}`; first pass 85/90 preserved, verifier-only defect; first runner failures preserved in `logs/first-runner-failed/`); compat + task-start PASS (`logs/compat-step27.log` sha256={refs['compat']}`, `logs/task-start-compat-step27.log` sha256={refs['taskstart']}`, backward-compatible, delta confined to .pdca/).
- CHECK report (as returned, pinned verbatim): `check-report-step27-accepted.md` sha256={refs['verdict']} (ses_d474ffc30ffeCh41rBzeV3U1I2; verdict `accepted` at N=27/r=1/n=1/3 on first CHECK — 105-FAST-AWAIT-1 met (capability inferred without `suspend` for readValue+caller, not obtainTask; without await the same caller infers false; compile/opt/llc exit 0; Task-only run returned handle with no status query/extraction), 105-FAST-AWAIT-2 met (fixture returned RanToCompletion before await; single status query and single extraction on same handle/taskId; ordinary return, no continuation registration/suspension/sync wait/poll/forced switch; pending control exit 87 with no extraction/return), 105-FAST-AWAIT-3 met (IR+disassembly tie seed to the same task's 35; five runs 7→42 x3, 0→35, 10→45; strong handle held to extraction, generated release exactly once, repeat no-op; commands/versions/target recorded); no confirmed candidate defects (sensitivity caveat recorded above); route CHECK→ACT). Accepted scope is the fast-path slice only.
- Independence (separate pinned record): `check-independence-actual-runs-step27.md` sha256={refs['indep']} (literal primary attestation, live host DB re-read: Executor ses_d47576f4cffeF5IoT97Waa0QDs pdca-executor opencode-go/muse-ember-1.1#max 76 records, 0 errors; CHECK ses_d474ffc30ffeCh41rBzeV3U1I2 pdca-check openai/gpt-6.2-sol#high 9 records, 0 errors; no alternate model/variant or failover in either session — independence satisfied on actuals).
- Counters/defect history: N=27/r=1/n=1/3 (opened at n=1 by fresh sole writer ses_d47576f4cffeF5IoT97Waa0QDs against primary-attested boundary pair sha256 3cd19bb0661fc244b0f0cfb9ed95c564c42c04484ef602888d70554ce507f7f7; CHECK accepted at n=1/3, no finding, no fix, no recurrence); Steps 1-26 closed history preserved in status.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 27 record; freeze pair sha256 f49320cd2569020eb8d79d54988600bdbf8bee599ce9373a92c1e9365d91b142, cmp exit 0, 1085565/1085565); packets/receipts `check-packet-step27-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step27-ready.md` sha256={refs['ready']}`; logs `logs/verify-step27.log` sha256={refs['verify']}`, `logs/fastawait-summary.log` sha256={refs['fastawait_summary']}`, `logs/pending-control-summary.log` sha256={refs['pending_summary']}`, `logs/sensitivity-summary.log` sha256={refs['sensitivity']}`, `logs/unsupported-summary.log` sha256={refs['unsupported']}`, `logs/metadata-blob-compare.log` sha256={refs['metadata_compare']}`, `logs/compat-step27.log` sha256={refs['compat']}`, `logs/task-start-compat-step27.log` sha256={refs['taskstart']}`; checkpoint log `../logs/external-checkpoint-copy-freeze-step27.log` sha256={refs['freeze_log']}`.
- Acceptance scope/limits: accepted Step 27 covers ONLY the already-completed fast path (static suspension-capability conclusion for readValue and its direct caller judged separately from runtime behavior; same Task's result 35 used with runtime seed 7 to return 42 through the generated caller without suspension/continuation registration/wait/poll/forced switch; pending control ended in explicit refusal without extracting a value). It does NOT credit pending-await lowering, continuation registration on pending tasks, real suspension/frame preservation, cross-thread migration of the same coroutine, both handoff orderings, direct CLR completion to a native trampoline, failure/cancellation, races, measurements, the mixed synchronous prototype, or general GC guarantees — all remaining #105 requirements stay preserved. It does NOT mark the campaign done (whole-goal CHECK remains) and does not by itself select/open Step 28 (planner boundary decision after ACT). No step-27 commit exists yet (local autocommit only after this retrospective closes ACT; push/PR require fresh user show+approve).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->", "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "## Contract: pdca/references/check.md" not in text, "candidate-check contract must not be in retrospective packet"
    assert "105-FAST-AWAIT-1" in text and "PENDING_UNSUPPORTED_BRIDGE" in text
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
