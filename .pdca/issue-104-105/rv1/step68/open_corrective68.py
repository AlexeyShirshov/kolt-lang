import pathlib, datetime, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8'); orig=text
SES='ses_d44cc4e7effeVK5mqLooi7F3HB'
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
print(f"now={NOW}")
def repl(old,new,label):
    global text
    c=text.count(old); print(f"{label}: count={c}")
    if c!=1: print(f"ABORT {label}"); sys.exit(1)
    text=text.replace(old,new,1)
repl("- cycle: `N=68` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=67→68 записан outgoing writer'ом шага 67 до открытия;",
     "- cycle: `N=68` · revision: `r=1` · attempt: `n=2` (corrective DO started after CHECK r1 `not accepted` at n=1/3, key step68-native-progress-window-classification first confirmed occurrence, fixes applied before n=2 start: 0; n=1 snapshots preserved in n1-snapshots/manifest.log sha256 8fe9cad669e2b6028fab610474abbb7d1703cd607cd6e00d550b90949d07a361; ACT-boundary advance N=67→68 записан outgoing writer'ом шага 67 до открытия;",
     "cycle-attempt")
repl("Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step68/final-report-105.md (sha256 a7624e256eb435811e0ab42397ba2c2fb5f44814549e7c33ce9e87ef9e01552f);",
     "Corrective DO at n=2 in progress (CHECK r1 pinned step68/check-report-step68-r1.md sha256 PLACEHOLDER; n=1 candidate below preserved in n1-snapshots/, wording will be replaced at freeze n=2). Кандидат n=1 был заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step68/final-report-105.md (sha256 a7624e256eb435811e0ab42397ba2c2fb5f44814549e7c33ce9e87ef9e01552f);",
     "do-result-preamble")
repl("(candidate FROZEN pending primary attestation; final-report-105.md sha256 a7624e256eb435811e0ab42397ba2c2fb5f44814549e7c33ce9e87ef9e01552f; verify 42 PASS; compat PASS; overlay none)",
     "(corrective DO at n=2 started, n=1 snapshots preserved (n1-snapshots/manifest.log sha256 8fe9cad6…); CHECK r1 not accepted (105-FINAL-RESULT-1 unmet, key step68-native-progress-window-classification); overlay none)", "steps-line")
# fill check sha
import hashlib
chk_sha=hashlib.sha256((root/'.pdca/issue-104-105/rv1/step68/check-report-step68-r1.md').read_bytes()).hexdigest()
text=text.replace("sha256 PLACEHOLDER", f"sha256 {chk_sha}",1)
print(f"check-report sha256={chk_sha}")
rows=[]
rows.append(f"{NOW} | CHECK | r1 | n=1 | CHECK report recorded (ses_d44c7aed9ffe7kyut357TCOXyT; pinned verbatim step68/check-report-step68-r1.md sha256 {chk_sha}): Step 68 not accepted at N=68/r=1/n=1/3 on frozen candidate a7624e25…01552f bound to attested freeze pair f8856e88…3be7bdff — 105-FINAL-RESULT-1 unmet (confirmed defect step68-native-progress-window-classification, first occurrence, no prior fix: §4 called 425/444 windows 'with progress' and 30208 median over 'windows with progress', whereas accepted step42 recomputation is windows with strictly counted marks, one-mark window strict LB 0), 105-FINAL-RESULT-2 met; non-blocking §8 reference to absent logs/verify68-summary.log; whole-goal verdict separately not accepted (STOP/done not reached: #104 gate met, #104 preservation unverified, 105-D2 unverified G1 -> PLAN boundary, evidence-only action wg104-preserved-since-step23 round 1 requested); outgoing attempt n=1 recorded here before corrective start | step68/check-report-step68-r1.md")
rows.append(f"{NOW} | DO | r1 | n=2 | DO started corrective: Step 68 corrective DO at n=2/3 started by same sole writer {SES} (N=68/r=1/n=2/3, manual, overlay none); CHECK key step68-native-progress-window-classification (first confirmed at n=1/3, fixes applied before: 0, no recurrence/escalation hold — first fix); n=1 snapshots preserved before any correction edit (n1-snapshots/manifest.log sha256 8fe9cad669e2b6028fab610474abbb7d1703cd607cd6e00d550b90949d07a361: final-report/do-report/packet/receipt/verifier/builder/freeze scripts + verify+freeze logs byte-identical copies); scope confined to report/status evidence bindings from preserved Step 42 recomputation (425/444 = windows with strictly counted marks, one-mark LB 0 caveat, medians 27392 all-444 / 30208 marked-subset labelled; §8 log path fix) plus separate evidence-only wg104-preserved-since-step23 round 1 comparison (Step 23 closure vs HEAD, no #104 rerun); no prototype/code changes, no product reruns, N/r unchanged, no commit before recheck acceptance | .pdca/status/issue-104-105.md (§Step 68); step68/check-report-step68-r1.md; step68/n1-snapshots/manifest.log")
if not text.endswith("\n"): text+="\n"
text+="\n".join(rows)+"\n"
status.write_text(text,encoding='utf-8')
print(f"wrote status {len(orig)}->{len(text)} now={NOW}")
