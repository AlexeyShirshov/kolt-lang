#!/usr/bin/env python3
"""Assemble Step 58 CORRECTIVE (n=2) ready recheck receipt from the frozen
pending packet: literal new attestation, BOTH prior CHECK verdicts
verbatim (r1 unverified at n=1; recheck round 1 confirmed-unmet),
round-1 NEGATIVE diagnostic evidence verbatim (labelled regression
baseline only), fix history for the confirmed defect, round-2 corrected
diagnostic verbatim, candidate pins, complete check.md + coder/dotnet
sections + frozen PLAN verbatim from the packet. Packaging only:
verifies pair/packet/pins/evidence bindings; holds on mismatch; no
status/candidate/counter changes, no runs/tests/edits."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step58"
EV1 = STEP + "/evidence-round1"
EV2 = STEP + "/evidence-round2"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PACKET = STEP + "/check-packet-step58-pending-attestation.md"
OUT = STEP + "/check-receipt-step58-corrective-recheck-ready.md"
PAIR_SHA = "e7f9737f9228d1ade5dccbdaeb81afeeaa7b14d9094f0ca6b88027723ef8bcbc"
PAIR_SIZE = 2794832
PACKET_SHA = "9532f922d62fe8be43d9c5130e6e0e0123de75c9b24d24497913a984c383c419"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step58-boundary.md"
PLAN_SHA = "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281"
HEAD = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
COPYLOG_SHA = "5b2a9ee54b85f3e4e36f7f1b1870128334c9692a55c19e25f060ae37c650b16f"
EV1REP_SHA = "2c836e3fdc5168a6353fcc6532f601f41fdcb28dbd9c1586a17670f33026b558"
EV1LOG_SHA = "0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96"
EV2REP_SHA = "738d886d2e8ada3ea536967e2d23737975232765ab8832a73d82dd9388c39345"
EV2LOG_SHA = "25e1b536df94f6ce6e911ad6ad7c430bba7a1df07f5bf20dc257e91f88e5e2cc"
EV2SUM_SHA = "105ca55894f55a30d143bfc3c15083ae1b66e0270b5d45e43a83af4032efbcb8"
MANIFEST_SHA = "0107a29e796af13f094c7d0a5affcdd264198871ab2d2b4299d59dba44528f51"
ORIGINALS = [
    (WT + "/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md", "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-104.md", "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487"),
    (WT + "/.pdca/issue-104-105/rv1/scout-issue-105.md", "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"),
]
BASE = "/home/alex/.agents/skills/pdca"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET = "/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
CODER_HEADINGS = [
    "## Existing-test compatibility",
    "### Code evidence requirements",
    "### Semantic probes",
    "### Coverage evidence lifecycle",
    "### Build and test command forms",
    "### Test run safety (every phase — DO and CHECK)",
    "### Security boundaries",
]
DOTNET_HEADINGS = [
    "## .NET toolchain and commands",
    "### Semantic tooling for C# symbols",
    "### Tests are judged on the applicable complete scope",
    "### Coverage comparison and report reuse",
    "### Freeze order and line endings",
    "### Integration lane",
    "### Test host safety (DO and CHECK)",
]
ATTESTATION = """PRIMARY ATTESTATION — step-58 corrective-attempt checkpoint pair (N=58/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: e7f9737f9228d1ade5dccbdaeb81afeeaa7b14d9094f0ca6b88027723ef8bcbc (identical on both copies, primary-computed)
- cmp exit 0; sizes 2794832/2794832; mtimes 2026-12-28 08:21:49 +0500 / 08:21:49 +0500.
- Git: ahead 27 (steps 31–57 local commits, not pushed); only status file modified-uncommitted; no step-58 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to e7f9737f…f8bcbc, superseding 35016620… pair.

Proceed with recheck of step 58 (attempt n=2/3): the same seed-41 exception (whose Message read throws) now converts normally to a fault outcome with return through native and exactly-once cleanup — diagnostic Message reading no longer interrupts conversion; target and success variants preserved; executor checks 211/211 as reported. No commit before acceptance; no push/PR without fresh approval."""
CHECK_R1 = """## Вердикт CHECK: `not accepted`

Шаг 58, `N=58/r=1/n=1/3`. Оба целевых отказа подтверждены на одной сборке. Не подтверждено более широкое требование: общий обработчик должен доводить обычное исключение из поддерживаемого callback до `fault`, даже если чтение диагностических данных самого исключения выбрасывает другое исключение.

Критерии замороженного PLAN соответствуют `105-S1` и `105-S3`, не противоречат исходной задаче и проверяемы. Вердикт относится только к шагу 58; #105 остаётся открытым.

| Критерий | Статус | Основание |
|---|---|---|
| `105-SYNC-CONTAIN-1` | `met` | Компиляция фактического `unifiedfaultsync.kolt` завершилась с `exit=0`. `UnifiedFaultHost registered 29` и `registered 30` запустили один и тот же бинарник с одинаковым `LD_LIBRARY_PATH`; привязка к одной сборке зафиксирована в `logs/unifiedfault-summary.log` и `logs/verify-step58.log:139–149`. В обеих трассах native-стадии 1/10 предшествуют входу в зарегистрированный callback и соответствующему `throw`: `FormatException` и `InvalidOperationException`, по одному вызову, оба `exit=0`. |
| `105-SYNC-CONTAIN-2` | `unverified` | Для обоих целевых запусков доказана цепочка `throw → catch → native 12/13 → штатный возврат → один MixedFaultException`: код `1` передан отдельно от payload, успешные результаты `88` и `91` не доставлены. Общий `catch (System.Exception)` не фильтрует эти типы по имени. Но внутри обработчика до возврата `1` есть виртуальный вызов `Exception.get_Message` (`logs/il-inspector-generated.log:79–84`, `IL_01f8`). Оба прогона проверяют только исключения, для которых этот вызов завершился успешно. |
| `105-SYNC-CONTAIN-3` | `met` | В обеих отказных и обеих успешных трассах корневой handle действителен до возврата из native; регистрация очищена, handle освобождён ровно один раз до `RESULT`. `UnifiedFaultHost registered 7` и `registered -2147483648` завершились с `exit=0`, кодом `0` и payload `22` и `-2147483647`. `missing 7` дал отдельный код `2` без вызова callback и без приобретения handle. Команды, версии, target и статусы сохранены в `logs/` и `runs/`. |

**Находка — `105-SYNC-CONTAIN-2`, блокирующая, `unverified`.** Обычное исключение из тела callback может иметь переопределённый `Message`, чтение которого выбрасывает исключение. Наличие виртуального вызова в обработчике подтверждено IL; фактический исход такого случая на замороженном адаптере не наблюдался. `verify58.py` с результатом 196/196 этот случай не покрывает. Это не утверждение, что какой-либо из двух сохранённых запусков допустил unwinding.

Совместимость подтверждена в границах шага: сравнения с HEAD и стартовым `a35bd10c…` показывают изменения только под `.pdca/`; изменений production-кода, штатной сборки или существующих тестов не выявлено. Уверенность высокая для наблюдавшихся сценариев. Фатальные сбои, другие ABI-пути, async и конкурентное освобождение не проверялись и не засчитываются.

**Маршрут: CHECK → DO, только сбор свидетельства.** Действие `step58-callback-fault-diagnostic`, раунд 1: через драйвер запросить у executor изолированный прогон на неизменных сгенерированном адаптере и native-библиотеке. Поддерживаемый callback должен выбросить обычное исключение, у которого чтение `Message` даёт различимое событие и выбрасывает второе обычное исключение. Нужна трасса, различающая штатный возврат native с кодом `1` и один отказ caller от прерывания преобразования при чтении `Message`; одного exit code недостаточно. Сохранить привязку бинарников, команду, трассу и фактический exit status. Уже доказанные варианты не повторять. Кандидат и счётчики не менять; автокоммит до принятия не выполнять."""
CHECK_R2 = """## Вердикт CHECK: `not accepted`

Шаг 58, `N=58/r=1/n=1/3`. Диагностический прогон на неизменных managed-адаптере и native-библиотеке **подтвердил дефект**: чтение `Message` внутри обработчика прервало преобразование обычного исключения из callback в `fault`. Привязка к замороженной сборке подтверждена совпадающими хэшами до и после прогона.

| Критерий | Статус | Основание |
|---|---|---|
| `105-SYNC-CONTAIN-1` | `met` | `UnifiedFaultHost registered 29` и `registered 30` завершились с `exit=0`: оба целевых типа исключений вышли из зарегистрированного callback, вызванного сгенерированным native-регионом одной сборки. Свидетельства в `logs/unifiedfault-summary.log` и `logs/verify-step58.log:139–149` сохраняют силу. |
| `105-SYNC-CONTAIN-2` | `unmet` | `UnifiedFaultDiagHost 41` завершился с `exit=-6` (`SIGABRT`). Трасса показывает вход из native, исключение из callback, затем `DIAG_MESSAGE_GETTER_ATTEMPT`. Стек локализует второе, необработанное `InvalidOperationException` в `get_Message`, вызванном из `ContainedAdjust`. Native-стадии 12/13, штатный возврат и отказ caller отсутствуют. Причина установлена по трассе и стеку, а не по коду завершения. |
| `105-SYNC-CONTAIN-3` | `unmet` | Успешные контроли по-прежнему подтверждают разделение outcome и payload, а исходные целевые прогоны — однократное освобождение. Но в проверенном вызове с seed 41 handle приобретён, а очистка регистрации и освобождение до выхода процесса не состоялись. Это следствие того же дефекта, не отдельная ошибка владения. |

**Находка:** `105-SYNC-CONTAIN-2/callback-fault-diagnostic` — блокирующая, `confirmed`, впервые подтверждена на `58/1/1`; исправлений ещё не применялось. Свидетельство: `evidence-round1/runs/run-diag-seed41-badmessage.log:5–24`. `SIGABRT` здесь — следствие срыва обработки обычного исключения, а не фатальный входной отказ вне области PLAN. Трасса подтверждает выход второго исключения из адаптера, но не устанавливает механизм раскрутки native-кадров.

Критерии согласованы с `105-S1` и `105-S3` и проверяемы. Совместимость неизменного кандидата сохраняется. Вывод ограничен синхронной границей шага 58; #105 остаётся открытым.

**Маршрут: CHECK → DO, корректирующая работа.** На следующем кандидате показать, что этот же диагностический сценарий даёт отдельный `fault=1`, штатный возврат native, ровно один отказ caller и однократное освобождение handle. Сохранить текущий отрицательный прогон для сравнения и подтвердить затронутые целевые и успешные варианты на новой сборке. Автокоммит — только после приёмки."""
FIX_HISTORY = """## Fix history — `105-SYNC-CONTAIN-2/callback-fault-diagnostic` (bound at packaging)

- First occurrence: CHECK r1 at `N=58/r=1/n=1/3` — `105-SYNC-CONTAIN-2` `unverified` (virtual `Exception.get_Message` inside the handler before returning fault 1; actual outcome unobserved). Evidence-only round 1 then observed the actual outcome on the unchanged n=1 adapter.
- Confirmation: recheck CHECK (round 1) at n=1/3 — defect `confirmed`, criteria `-2`/`-3` `unmet` for the seed-41 diagnostic call (conversion interrupted at Message read, SIGABRT exit=-6, no native return, no cleanup). Prior fix count before correction: **0** (verified in status history before editing).
- Preservation before correction: n=1 candidate snapshot in `n1-snapshots/` (`manifest.log` sha256 `0107a29e796af13f094c7d0a5affcdd264198871ab2d2b4299d59dba44528f51`, 12 snapshot files incl. the negative diagnostic trace/report and n=1 compiler/generated/verify/packet copies); attempt advanced `n=1→2/3` only at the start of substantive correction (`open_corrective58.py`), `N/r` unchanged.
- Fix 1 (corrective DO at n=2/3): `fix58_n2.py` asserted replacements in `compiler/kolt_unifiedfault_native.py` — the generated adapter's catch now protects the Message diagnostic read (`try { message = ex.Message; } catch (Exception) { message = "<message-getter-threw>"; }`), capability `containmentRule` and scope comment updated; no unprotected `exceptionMessage={ex.Message}` remains; outcome/payload separation, common-handler rule (no fixture type-name matching) and successful paths unchanged; native IR (`unifiedfault.ll` sha256 `65cf3668…`) and library (`libunifiedfault.so` sha256 `499d408d…`) byte-identical to n=1.
- Corrected-build proof bound here: same seed-41 diagnostic scenario (diag sources byte-identical to round 1) now completes — `CALLBACK_ADAPTER_CATCH exceptionMessage=<message-getter-threw> outcome=1` before C-ABI return, native stages 12/13, LINK5 normal return, exactly one caller refusal, cleared/released exactly once, exit 0 (`evidence-round2/…` verbatim below); affected Format/InvalidOperation targets and success/extreme/missing controls rerun on the corrected build with no regression (packet evidence index). Executor verifier: `verify58.py` 211/211 PASS. Defect closure verdict belongs to recheck CHECK.
"""
LIMITS = """
## Recheck scope and known limits (judge transparently)
- Recheck scope is the CORRECTED frozen Step 58 candidate at `N=58/r=1/n=2/3` (attempt advanced n=1→2 only at the start of substantive correction; `N/r` unchanged), bound by the 60 candidate pins in the frozen pending packet (re-verified at this packaging) plus the round-1 negative diagnostic (labelled regression baseline ONLY — not corrected-candidate evidence) and the round-2 diagnostic on the corrected build.
- Prior verdicts (literal above): CHECK r1 at n=1/3 `not accepted` (`105-SYNC-CONTAIN-2` unverified); recheck round 1 at n=1/3 `not accepted` (defect `105-SYNC-CONTAIN-2/callback-fault-diagnostic` confirmed/unmet on the unchanged n=1 adapter: Message read inside the handler interrupted conversion, SIGABRT exit=-6, no native return/caller refusal/cleanup in the seed-41 call). Fix history is bound above: first confirmed at n=1/3, no prior fix, n=1 snapshot preserved before editing, fix 1 = protected Message read.
- Corrected outcome to judge: on the corrected build the SAME seed-41 scenario (diag sources byte-identical to round 1) converts normally — protected read falls back to `<message-getter-threw>`, fault outcome `1` with dummy payload `0` is produced before C-ABI return, native stages 12/13 refuse by code with no success branch, exactly one caller refusal follows normal native return, handle cleared/released exactly once before exit, host exit 0 stderr empty (round-2 run log verbatim above). Affected targets (seed 29 FormatException, seed 30 InvalidOperationException on one corrected build) and success/extreme/missing controls were rerun with no regression (packet runs/logs; verifier 211/211 incl. snapshot-manifest, protected-read and round-2 checks).
- The n=1 SIGABRT trace (`evidence-round1/…`, exit=-6) is included ONLY as the labelled regression baseline for comparison; it is not evidence about the corrected build. Limits: one diagnostic type with a throwing `Message` getter (other throwing accessors such as `StackTrace`/`ToString` not exercised), exercised fixture types seeds 29/30, single thread/process/machine/runtime; fatal process failures, other ABI paths, general CLR lowering, async paths, concurrent release/ABA and forced-GC cleanup not claimed. #105 whole remains open; defect-closure and criteria verdicts belong to recheck CHECK.
- Freeze-log disclosure (verified at packaging): `logs/external-checkpoint-copy-freeze58-n2.log` (sha256 `5b2a9ee54b85f3e4e36f7f1b1870128334c9692a55c19e25f060ae37c650b16f`) was written after the pending packet was built in the same corrective dispatch, so it is not among the packet pins; its body binds `sha_src=e7f9737f9228d1ade5dccbdaeb81afeeaa7b14d9094f0ca6b88027723ef8bcbc` with `cp_exit=0`/`cmp_exit=0`. `freeze_correct58.py`/`copy_checkpoint_freeze58_n2.py`/`build_packet58_n2.py`/`freeze58_n2_hashupdate.py` ARE packet pins or corrective packaging bound by the pin loop (freeze-script hash-coherence update after an anchor fix is disclosed in `freeze58_n2_hashupdate.py`); this receipt's builder `evidence-round2/make_ready58_corrective_recheck.py` is post-packet packaging. Originals bound by hash below were verified unchanged at packaging.
"""


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def extract(path, heading):
    lines = open(path, encoding="utf-8").read().splitlines()
    lvl = len(heading) - len(heading.lstrip("#"))
    start = None
    for i, ln in enumerate(lines):
        if ln.rstrip() == heading:
            start = i
            break
    if start is None:
        raise AssertionError(f"heading not found {heading} in {path}")
    out = [lines[start]]
    for ln in lines[start + 1:]:
        if ln.startswith("#"):
            if len(ln) - len(ln.lstrip("#")) <= lvl:
                break
        out.append(ln)
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"

def main():
    errs = []
    status_pre = sha(STATUS)
    for p in (STATUS, EXT):
        if sha(p) != PAIR_SHA:
            errs.append(f"pair sha {p} {sha(p)}")
        if os.path.getsize(p) != PAIR_SIZE:
            errs.append(f"pair size {p} {os.path.getsize(p)}")
    c = subprocess.run(["cmp", STATUS, EXT], capture_output=True, text=True)
    if c.returncode != 0:
        errs.append(f"cmp exit {c.returncode}")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
    br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
    if head != HEAD:
        errs.append(f"HEAD {head}")
    if br != "experiment/104-105-native-async":
        errs.append(f"branch {br}")
    if top != WT:
        errs.append(f"top {top}")
    if sha(PACKET) != PACKET_SHA:
        errs.append(f"packet sha {sha(PACKET)}")
    if sha(PLAN) != PLAN_SHA:
        errs.append("plan sha")
    for p, want in ORIGINALS:
        if not os.path.isfile(p) or sha(p) != want:
            errs.append(f"original pin mismatch {p}")
    ev_files = [
        (EV1 + "/evidence-report-step58-round1.md", EV1REP_SHA),
        (EV1 + "/runs/run-diag-seed41-badmessage.log", EV1LOG_SHA),
        (EV2 + "/evidence-report-step58-round2.md", EV2REP_SHA),
        (EV2 + "/runs/run-diag-seed41-badmessage.log", EV2LOG_SHA),
        (EV2 + "/logs/diag-summary.log", EV2SUM_SHA),
        (STEP + "/n1-snapshots/manifest.log", MANIFEST_SHA),
        (STEP + "/logs/external-checkpoint-copy-freeze58-n2.log", COPYLOG_SHA),
    ]
    for p, want in ev_files:
        if not os.path.isfile(p) or sha(p) != want:
            errs.append(f"evidence pin mismatch {p}")
    fl = open(STEP + "/logs/external-checkpoint-copy-freeze58-n2.log", encoding="utf-8").read() if os.path.isfile(STEP + "/logs/external-checkpoint-copy-freeze58-n2.log") else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("freeze copy log does not bind attested pair")
    status_text = open(STATUS, encoding="utf-8").read()
    for h, lab in [(PACKET_SHA, "packet sha in status"), (EV2LOG_SHA, "round2 diag sha in status")]:
        if h not in status_text:
            errs.append(lab + " missing")
    packet = open(PACKET, encoding="utf-8").read()
    if packet.splitlines()[-1] != "<!-- end CHECK handoff -->":
        errs.append("packet last line")
    if re.search(r"^- \S+ MISSING$", packet, re.M):
        errs.append("packet carries an unexpected MISSING pin")
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", packet, re.M)
    if len(pins) < 12:
        errs.append(f"pins parsed {len(pins)}")
    for rel, expected in pins:
        p = os.path.join(STEP, rel)
        if not os.path.isfile(p):
            errs.append(f"pin missing {rel}")
        elif sha(p) != expected:
            errs.append(f"pin mismatch {rel}")
    check_md = open(os.path.join(BASE, "references", "check.md"), encoding="utf-8").read()
    plan_text = open(PLAN, encoding="utf-8").read()
    if check_md.rstrip() not in packet:
        errs.append("check.md not verbatim in packet")
    if plan_text.rstrip() not in packet:
        errs.append("plan not verbatim in packet")
    secs = []
    for h in CODER_HEADINGS:
        secs.append(extract(CODER, h))
    for h in DOTNET_HEADINGS:
        secs.append(extract(DOTNET, h))
    for s in secs:
        if s.rstrip() not in packet:
            errs.append(f"section not verbatim in packet: {s.splitlines()[0]}")
    if "N=58/r=1/n=2/3" not in packet:
        errs.append("packet counters not n=2")
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    marker = "===== pdca references/check.md ====="
    assert marker in packet
    body = packet[packet.index(marker):]
    endm = "<!-- end CHECK handoff -->"
    assert body.rstrip().endswith(endm)
    body = body.rstrip()[: -len(endm)].rstrip() + "\n"
    pin_lines = "\n".join(f"- {rel} {h}" for rel, h in pins)
    orig_block = ("Originals bound unchanged at packaging (exact hashes re-verified by make_ready58_corrective_recheck.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA + ".\n")
    ev1rep = open(EV1 + "/evidence-report-step58-round1.md", encoding="utf-8").read()
    ev1log = open(EV1 + "/runs/run-diag-seed41-badmessage.log", encoding="utf-8").read()
    ev2rep = open(EV2 + "/evidence-report-step58-round2.md", encoding="utf-8").read()
    ev2log = open(EV2 + "/runs/run-diag-seed41-badmessage.log", encoding="utf-8").read()
    header = """# CHECK receipt — Step 58 CORRECTIVE RECHECK READY (attempt n=2/3; freeze pair attested by primary)
READY for independent recheck CHECK: the corrective-attempt checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen packet, every candidate pin carried in it, snapshot/evidence bindings and verbatim sections before assembling this receipt (mismatch would hold packaging). Counters N=58/r=1/n=2/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no edits.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n"
            + "## Prior CHECK verdicts (literal, supplied by driver)\n\n"
            + "### CHECK r1 at n=1/3 (unverified)\n\n" + CHECK_R1 + "\n\n"
            + "### Remediated recheck at n=1/3 after evidence round 1 (confirmed unmet)\n\n" + CHECK_R2 + "\n\n"
            + FIX_HISTORY + "\n"
            + "## Round-1 NEGATIVE diagnostic evidence — labelled REGRESSION BASELINE ONLY (verbatim, n=1 unchanged adapter)\n\n"
            + f"### evidence-round1/evidence-report-step58-round1.md (verbatim, sha256 {EV1REP_SHA})\n\n" + ev1rep.rstrip() + "\n\n"
            + f"### evidence-round1/runs/run-diag-seed41-badmessage.log (verbatim, sha256 {EV1LOG_SHA}; exit=-6 SIGABRT baseline)\n\n" + ev1log.rstrip() + "\n\n"
            + "## Corrected-build diagnostic evidence (attempt n=2, verbatim)\n\n"
            + f"### evidence-round2/evidence-report-step58-round2.md (verbatim, sha256 {EV2REP_SHA})\n\n" + ev2rep.rstrip() + "\n\n"
            + f"### evidence-round2/runs/run-diag-seed41-badmessage.log (verbatim, sha256 {EV2LOG_SHA}; exit=0 corrected)\n\n" + ev2log.rstrip() + "\n\n"
            + "## Candidate identity pins (verified at packaging against the corrected frozen candidate)\n\n"
            + pin_lines + "\n\n" + orig_block + "\n"
            + "## Frozen packet body (complete check.md + pdca-coder + pdca-dotnet sections + frozen PLAN, verbatim from the attested packet)\n\n"
            + body + LIMITS + "\n<!-- end CHECK handoff -->\n")
    assert text.splitlines()[-1] == endm
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION in text
    assert CHECK_R1 in text and CHECK_R2 in text
    assert ev1rep.rstrip() in text and ev1log.rstrip() in text
    assert ev2rep.rstrip() in text and ev2log.rstrip() in text
    for s in secs:
        assert s.rstrip() in text, s.splitlines()[0]
    for rel, expected in pins:
        assert expected in text, rel
    for p, want in ORIGINALS:
        assert want in text, p
    assert COPYLOG_SHA in text and MANIFEST_SHA in text
    if sha(STATUS) != status_pre:
        print("HOLD: status changed during packaging", file=sys.stderr)
        return 1
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    assert sha(STATUS) == PAIR_SHA
    assert sha(PACKET) == PACKET_SHA
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA} status_unchanged=True candidate_unchanged=True")
    return 0

if __name__ == "__main__":
    sys.exit(main())
