#!/usr/bin/env python3
"""Build build_packet28c.py (corrective packet builder) from
build_packet28.py: corrective brief claims, red/green evidence pointers,
extra pins for prior CHECK/round1/corrective scripts and red snapshot."""
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S=WT+"/.pdca/issue-104-105/rv1/step28"
src=open(S+"/build_packet28.py",encoding="utf-8").read()
def rep(old,new,cnt=1):
    global src
    assert old in src, old[:180]
    src=src.replace(old,new,cnt)
rep('''"""Assemble Step 28 PENDING-attestation CHECK packet''',
'''"""Assemble Step 28 CORRECTIVE (fix 1, n=2) PENDING-attestation CHECK packet''')
rep('''completion held until confirmed yield and observable loop progress while the Task is still pending;''',
'''completion held until confirmed yield and observable loop progress while the Task is still pending; CORRECTIVE (fix 1 at n=2 for defect step28-pending-loop-dispatch-absent): after the confirmed yield and before the gate opens, the loop-owner thread pumps a queue of three real work items unrelated to resume delivery (library bytes/text reads with checksums and an in-memory payload checksum), each traced LOOP_DISPATCH_EXECUTED with taskState=Pending on the owner thread — this dispatch never delivers the resume, which still arrives only via the CLR continuation calling the native trampoline after gate completion;''')
rep('''only then Reader.CompletePending(35);''',
'''only then Reader.CompletePending(35) — in the corrective candidate the interval between HOST_YIELD_ACK and the gate additionally contains three LOOP_DISPATCH_EXECUTED events (items lib-bytes/lib-text/payload-checksum, results recomputed by the verifier from the actual library artifact) executed by the owner-thread pump before the gate; the comparable RED run of the preserved original host source against the same library exits 0 with result 42 but zero dispatch events (logs/run-red-old-001.log), and the first red attempt with an apphost-only copy failed exit 154 and is preserved (logs/first-corrective-failed/);''')
rep('''- Git policy: no commit before independent CHECK acceptance;''',
'''- Corrective comparable red/green (fix 1): RED = original-candidate host rebuilt by the runner from the preserved byte-identical source `sensitivity/preserved/red-old-host/Program.cs` sha256 802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e against the same `libpendingawait.so` (unchanged, sha256 067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e): exit 0, RESULT=OK result=42, LOOP_PROGRESS present, LOOP_DISPATCH_EXECUTED absent. GREEN = corrected host (Program.cs sha256 ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118): five pending runs exit 0, each with exactly three LOOP_DISPATCH_EXECUTED (lib-bytes length/checksum, lib-text lines, payload weighted checksum — all recomputed by the verifier from the actual artifacts) on the loop-owner thread/osTid between HOST_YIELD_ACK and HOST_COMPLETING_GATE while taskState=Pending, loopDispatched=3 in RESULT. Prior CHECK r1 (`check-report-step28-r1.md` sha256 0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f, 105-PENDING-1 unverified) and recheck (`check-report-step28-recheck.md` sha256 67f7952681c3045b2b18a5c5942d232121456d171337931babe881803410ebf2, 105-PENDING-1 unmet, defect confirmed) and the round-1 investigation (`step28-pending-loop-dispatch-round1.md` sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37) are pinned in the file list for the recheck judge; verifier now 134/134 PASS (logs/verify-step28.log sha256 068124312f9e426290c78faa807dcd737a5ca0ac929bff55b9dbf73b07558eb0).
- Git policy: no commit before independent CHECK acceptance;''')
rep('''  - observation-step28.md — route,''',
'''  - check-report-step28-r1.md, check-report-step28-recheck.md, step28-pending-loop-dispatch-round1.md — prior CHECK verdicts (unverified → unmet defect step28-pending-loop-dispatch-absent) and the evidence-only round-1 investigation that located the absent dispatch in the frozen host window.
  - logs/run-red-old-001.log + logs/build-red-old-host.log, sensitivity/preserved/red-old-host/ (Program.cs, RedOldHost.csproj, out/) — comparable RED from the preserved original host source against the same library (no dispatch); logs/first-corrective-failed/ — preserved apphost-only red failure exit 154.
  - observation-step28.md — route,''')
rep('''the one ManualResetEventSlim wait is host outcome observation after gate completion, not resume delivery''',
'''the one ManualResetEventSlim wait is host outcome observation after gate completion, not resume delivery; corrective loop dispatch likewise never delivers resume — it is unrelated queued work pumped by the owner thread before the gate''')
# extra pins
rep('''"inspector/Program.cs","inspector/Step28Inspector.csproj"]:''',
'''"inspector/Program.cs","inspector/Step28Inspector.csproj","check-report-step28-r1.md","check-report-step28-recheck.md","step28-pending-loop-dispatch-round1.md","corrective_start28.py","round1_status28.py","copy_checkpoint_round1_28.py","make_packet28c.py","build_packet28c.py","sensitivity/preserved/red-old-host/Program.cs","sensitivity/preserved/red-old-host/RedOldHost.csproj","logs/first-corrective-failed/run-red-old-001.log"]:''')
out=S+"/build_packet28c.py"
open(out,"w",encoding="utf-8",newline="\n").write(src)
print("packet28c builder built sha256="+hashlib.sha256(src.encode()).hexdigest()+" size="+str(len(src.encode()))+" -> "+out)
