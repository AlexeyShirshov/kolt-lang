# Evidence round 1 — `step25-body-only-same-path` (105-SRC-NATIVE-2)
Evidence-only round 1 for CHECK r1 (source `/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/check-report-step25-r1.md` sha256 f456714d7d6309bf92f533441ecd3ae3c8d8491ba56789f48f89148cbe3d7b51, CHECK session ses_d477a064dffedrK3qbAR6ODGyK, verdict `not accepted` at N=25/r=1/n=1/3). Frozen candidate unchanged (pins verified before the runs; see manifest and §Identity); counters unchanged; no other checks rerun; this file makes no verdict — recheck judges.
## Identity verified before runs (hold on mismatch)
- checkpoint pair (status == external): sha256 b9ab176a37934a6136a3b70583e2cbba4d616ef71649f5e02e94358d43b7d32e both copies, cmp exit 0 (recomputed).
- ready receipt `check-receipt-step25-ready.md` sha256 aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f; pending packet sha256 7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832; frozen candidate observation/do-report/compiler/samples/IR/verify-log pins all matched HARD_PINS in `evidence_round1_25.py` before any run.
- HEAD b013c37a8661c2b0eda5a68e78336282531a1d40 (recomputed).

## Bounded proving action (same paths, only the body edited)
Isolated temporary work area `/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/round1/work/`; the identical input path `/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/round1/work/compute.kolt`, output paths
`/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/round1/work/compute.ll`, `/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/round1/work/compute.o`, `/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/round1/work/host.c`, `/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/round1/work/native-compute`, the identical argv at every stage, the identical signature
`fun compute(a: Int, b: Int): Int {` and the identical native arguments `(7, 5)` were used for both
variants. Between the variants ONLY lines 2-3 (the function body) of that same temporary input file were
edited in place; the signature line and closing brace are byte-identical. Per-stage logs:
`logs/round1-bodyonly-{v1,v2}-{compile,opt-verify,llc,nm,link,native-7-5}.log` (argv/cwd/exit/stdout/stderr/UTC each;
LLVM-tool logs record `LD_LIBRARY_PATH=/home/alex/.local/llvm-14/usr/lib/llvm-14/lib:/home/alex/.local/llvm-14/usr/lib/x86_64-linux-gnu`).

Input diff (temporary `compute.kolt`, before → after body-only edit):

```diff
--- work/compute.kolt before edit
+++ work/compute.kolt after body-only edit
@@ -1,4 +1,4 @@
 fun compute(a: Int, b: Int): Int {
-    val t = a * 3 + b
-    return t - 7
+    val t = a * 5 + b
+    return t + 11
 }
```

Input sha256 before edit `c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626` (= frozen `samples/v1-compute.kolt`), after edit
`5561b818ffb87ce740485d2361aed4a30c4d3ec23664279ffde0461a637d8a95` (= frozen `samples/v2-compute.kolt`): the edited content equals the frozen
samples, but in the original runs the two samples were compiled via *different* input AND output paths,
whereas here the path set is literally identical.
## Raw results of this round
| variant | compile | opt-verify | llc | nm | link | native (7, 5) stdout | work IR sha256 (preserved) |
|---|---|---|---|---|---|---|---|
| v1 | 0 | 0 | 0 | 0 | 0 | `19` | 1faa9d36ecc7b024645e231afb27d33a9d03f627659e579e4a42c674ae63639f |
| v2 | 0 | 0 | 0 | 0 | 0 | `51` | df46fec10aac29672221c025f5ab08ad3512df1e1d57e32ee78986d1bbd10626 |

Host file `/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step25/round1/work/host.c` generated once from the v1 IR signature and reused unchanged for v2: sha256 before v2 run `f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce`, after `f16dc93870a67df5d7c1b0f704b594217d1458464a8d3b58c49eeafb6f250cce` (identical file, never regenerated between variants).

IR diff (preserved `compute.ll` at the same work path, v1 → v2):

```diff
--- v1/compute.ll (same work path)
+++ v2/compute.ll (same work path)
@@ -6,8 +6,8 @@
 
 define i32 @compute(i32 %a, i32 %b) {
 entry:
-  %v1 = mul i32 %a, 3
+  %v1 = mul i32 %a, 5
   %v2 = add i32 %v1, %b
-  %v3 = sub i32 %v2, 7
+  %v3 = add i32 %v2, 11
   ret i32 %v3
 }
```
## Preserved artifacts
Per-variant snapshots under `round1/preserved/v{1,2}/` (`compute.kolt`, `compute.ll`, `compute.o`, `host.c`, `native-compute`); full hash/size manifest: `logs/round1-artifact-manifest.log` sha256 5b073b4fb169091b4b9d66d8a6907319875bf12bb4caf28f1e44d0ff8aa5fab7. Native executables are rebuilt copies from this round's link steps at the fixed work path.

## Limits
Only the bounded action above was run (compile/opt/llc/nm/link/native at (7, 5) per variant in the temporary area); no other step-25 checks were rerun, no candidate/product/status content was changed by the runs (status bookkeeping for this evidence round is recorded separately by the sole writer), and Task/suspension/CLR interop remain out of scope as reported by CHECK.
