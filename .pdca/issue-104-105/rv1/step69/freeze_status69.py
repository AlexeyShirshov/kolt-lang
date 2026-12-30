import pathlib, hashlib, datetime, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s69=root/'.pdca/issue-104-105/rv1/step69'
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8'); orig=text
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
SES='ses_d44ba45a5ffe4uh19xQxC0EqeU'
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
obs_sha=sha(s69/'observation-step69.md'); do_sha=sha(s69/'do-report-step69.md')
pkt_sha=sha(s69/'check-packet-step69-pending-attestation.md'); ver_sha=sha(s69/'logs/verify-step69.log')
lib_sha=sha(s69/'build/librepeat69.so')
print(f"now={NOW} obs={obs_sha} do={do_sha} packet={pkt_sha} verify={ver_sha} lib={lib_sha}")
def repl(old,new,label):
    global text
    c=text.count(old); print(f"{label}: count={c}")
    if c!=1: print(f"ABORT {label}"); sys.exit(1)
    text=text.replace(old,new,1)

do_result=(f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step69/observation-step69.md (sha256 {obs_sha}); "
f"do-report-step69.md (sha256 {do_sha}); check-packet-step69-pending-attestation.md (sha256 {pkt_sha}, PENDING attestation, не ready receipt). "
f"Защитное свидетельство 105-D2/G1 (105-G1-1..3) на принятой generation-aware линии шага 39 fix2: компилятор/мост/исходник/фикстура байт-в-байт (пины logs/identity-pins.log), хост — копия probe-host только с режимом g1reuse (patch_host69.py; оригинал шага 39 не тронут); собранная библиотека sha256 {lib_sha} байт-в-байт совпадает с принятой библиотекой шага 39 fix2. "
f"Два процесса g1reuse (seed 7/1000): циклы 1–9 pending await на фактическом сгенерированном пути; цикл 1 закрыт+освобождён, цикл 9 (gen 9) занимает тот же физический слот 0 (TOKEN_CREATE gen1/gen9 один указатель, handle 0x8→0x48 — естественный round-robin без принуждения адресов). На живой pending-операции цикла 9: G1_CURRENT_ADMIT_1 (resolve current, genQuery=9, OPEN, child-frame current) → G1_STALE_REFUSE_1 (старый gen1: query/state −1×4 без раскрытия, resolve NULL, try/close/wait/tokenRelease отказаны, resume/ack INT_MIN stage=13 до ownership/frame-доступа) → G1_CURRENT_ADMIT_2 (тот же resolve-указатель) → G1_HAMMER вторым OS-потоком 300×12 отказов при закрытом gate → обычный ack→gate→continuation origin=1 (result 50/1043, ровно один TASK_RESULT_EXTRACT на handle) → G1_STALE_POSTCOMPLETE (liveTokens=1, stale release/close отказаны) → cleanup current ровно один раз (destroys=2, tokenRelease=1/0, live/active=0). Состояние live-операции сверено нетронутым после каждой станции; stage=13 трейсов 622 на процесс. "
f"Runner exit 0 failures=[] (logs/run-summary.log; after/obtain контроли на той же библиотеке, 2 binding-пробы exit 1 без выхода); verify69 86/86 exit 0 (logs/verify-step69.log sha256 {ver_sha}) — пины, репарсинг трасс, IR resolve-first в обоих generated-входах, bridge-якоря per-entry валидации, compat. Сохранённые dev-неудачи logs/first-failed/ (pass1 raw-blob vs resolved identity; pass2 ожидание ownershipActive на POSTCOMPLETE) — библиотека между попытками не менялась. Compat PASS backward-compatible (working vs HEAD только status; кумулятивно a35..HEAD 9676 путей, все под .pdca/). Вывод ограничен G1: общая потокобезопасность реестров, произвольные GC-порядки и pointer-form после resolve не заявляются. Вердикт принадлежит CHECK; whole-goal PASS для STOP/done не дан и не предрешён.")
repl("DO in progress (protective G1 evidence on the checked step-39 generation-aware prototype line being built and exercised; candidate not yet frozen). Verdict belongs to CHECK.",
     do_result, "do-result")
repl("`not run: DO candidate not yet frozen (Step 69)`",
     "`not run: candidate frozen pending primary attestation (Step 69)`", "check-record")
repl("(overlay pdca-dotnet); Step 67 candidate FROZEN pending attestation",
     f"(overlay pdca-dotnet); Step 69 candidate FROZEN pending attestation (observation sha256 {obs_sha[:8]}…{obs_sha[-8:]}; verify 86/86 PASS; compat PASS); Step 67 candidate FROZEN pending attestation", "form-line-freeze")

changed_old="""- .pdca/issue-104-105/rv1/step69/* → рабочее пространство шага 69 (копия принятой generation-aware линии шага 39 с новым режимом хоста, сборка, прогоны, verifier/compat скрипты и логи, DO-отчёт, CHECK-пакет pending attestation)"""
changed_new=f"""- .pdca/issue-104-105/rv1/step69/observation-step69.md → защитное свидетельство 105-D2/G1 (105-G1-1..3): протокол принятой линии, станции admission/refusal/hammer/postcomplete, привязка одного исхода и одного cleanup, пределы
- .pdca/issue-104-105/rv1/step69/{{do-report-step69.md, check-packet-step69-pending-attestation.md}} → DO-отчёт, CHECK-пакет pending attestation (полный check.md + overlay coder/dotnet + PLAN шага 69 verbatim; не ready receipt)
- .pdca/issue-104-105/rv1/step69/proto/{{compiler,bridge,samples,fixture-cancel,inspector}} → байт-в-байт копии принятой generation-aware линии шага 39 fix2 (пины в identity-логах)
- .pdca/issue-104-105/rv1/step69/proto/host69/Program.cs → копия принятого probe-host с новым режимом g1reuse (патч patch_host69.py; оригинал шага 39 не тронут)
- .pdca/issue-104-105/rv1/step69/{{open_status69.py, scaffold69.py, patch_host69.py, run_step69.py, collect_compat69.py, verify69.py, build_packet69.py, freeze_status69.py, copy_checkpoint_freeze69.py}} → скрипты открытия/скаффолда/патча хоста/сборки-прогонов/compat/verifier/упаковки/freeze (production-код не тронут)
- .pdca/issue-104-105/rv1/step69/logs/* → свидетельства (runner g1reuse×2 + after/obtain, verify 86 PASS, compat PASS, first-failed снимки двух dev-попыток, external-checkpoint-copy-freeze-step69)"""
repl(changed_old, changed_new, "changed-files")
repl("modified this dispatch (Step 69 opening)",
     "modified this dispatch (Step 69 opening + candidate freeze)", "git-state")

rows=[]
rows.append(f"{NOW} | DO | r1 | n=1 | source-dependent evidence recorded (recording-time row; per-log UTC inside logs): opened Step 69 against primary-attested boundary pair sha256 362bf8d6d327d31d5b6b37cda9f99feba8fcde9a4a90476ea5dcb52a09f109b8 (cmp exit 0, 3391627/3391627); protective G1 evidence on accepted step-39 fix2 generation-aware line copied byte-identical into proto/ (compiler a1477e10…/bridge b3cd3118… pinned; step39 originals untouched), only copied host gains mode g1reuse (patch_host69.py, host69 sha256 1afbeba8…); built librepeat69.so sha256 {lib_sha} byte-identical to accepted step39 fix2 library, pre-IR identical to step39 n=2; two g1reuse processes (seed7 result50, seed1000 result1043): 9/9 pending cycles on actual generated path, cycle1 closed+released (gen1 handle 0x8), cycle9 gen9 same physical slot0 pointer (TOKEN_CREATE same ptr, handle 0x48); stations on live cycle9: G1_CURRENT_ADMIT_1 (resolve current, genQuery9, OPEN, child==yield) -> G1_STALE_REFUSE_1 (stale gen1: gen/isRetired/retiredClaim/ownershipState -1 no disclosure, resolve NULL, try/close/wait/releaseResume/tokenRelease refused, resume/ack INT_MIN stage13 before ownership/frame access) -> G1_CURRENT_ADMIT_2 same resolved ptr -> G1_HAMMER second thread 300x12 refusals while pending -> ack/gate -> SEQ_RESUMED origin=1 claim=1 resume_count=1 exactly one outcome -> G1_STALE_POSTCOMPLETE (liveTokens1, stale refused) -> SEQ_CLEANUP destroys=2 tokenRelease=1/0 live/active=0; live op state verified untouched after each station; stage13 traces 622/process; canonical after(result42 claim1)+obtain controls same library; 2 binding probes exit1 no output; runner exit0 failures=[] (logs/run-summary.log), verify69 86/86 exit0 (logs/verify-step69.log sha256 {ver_sha}) incl IR resolve-first prologues + bridge per-entry anchors + compat PASS (cumulative a35..HEAD 9676 paths confined .pdca/); preserved dev failures logs/first-failed/ (pass1 raw-blob vs resolved identity, pass2 POSTCOMPLETE ownershipActive expectation; library unchanged between attempts); conclusion limited to G1 considered overlaps, no general registry thread-safety/arbitrary GC claims | step69/observation-step69.md; step69/logs/run-g1reuse-seed7.log; step69/logs/run-g1reuse-seed1000.log; step69/logs/verify-step69.log; step69/logs/run-summary.log")
rows.append(f"{NOW} | DO | r1 | n=1 | Step 69 candidate FROZEN pending attestation (observation sha256 {obs_sha}; do-report sha256 {do_sha}; check-packet sha256 {pkt_sha} — PENDING, not a ready receipt; verify 86/86 PASS, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run in this dispatch (local verdict on 105-G1-1..3 and separate whole-goal verdict belong to independent CHECK; STOP/done still requires explicit independent PASS of whole original goal, may be given in same CHECK, separate final CHECK gets no new step number); no commit/push/PR/fetch/tracking changes/publication, no done declaration | step69/do-report-step69.md; step69/check-packet-step69-pending-attestation.md; step69/logs/external-checkpoint-copy-freeze-step69.log (written at copy)")
if not text.endswith("\n"): text+="\n"
text+="\n".join(rows)+"\n"
status.write_text(text,encoding='utf-8')
print(f"wrote status {len(orig)}->{len(text)} now={NOW}")
