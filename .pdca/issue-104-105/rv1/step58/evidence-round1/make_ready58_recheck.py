#!/usr/bin/env python3
"""Assemble Step 58 RECHECK ready receipt (evidence round 1) from the
frozen candidate ready receipt + literal prior CHECK r1 + verbatim
round-1 diagnostic evidence. Packaging only: verifies attested pair,
frozen ready receipt, every candidate pin, evidence bindings and
verbatim sections; holds (exit 1, no write) on any mismatch. Does not
modify status/candidate/counters. No runs/tests/edits."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step58"
EV = STEP + "/evidence-round1"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
IN = STEP + "/check-receipt-step58-ready.md"
OUT = STEP + "/check-receipt-step58-recheck-ready.md"
PAIR_SHA = "35016620fc9544b85d6c252cecfea429d8cba6028095ad8a66820fbcdad33da7"
PAIR_SIZE = 2784425
READY_SHA = "b38915eb3b07568d10705ab035dc2e4fb68163c7aebed2c9d36ba4cdcf97e169"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step58-boundary.md"
PLAN_SHA = "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281"
HEAD = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
EVREP_SHA = "2c836e3fdc5168a6353fcc6532f601f41fdcb28dbd9c1586a17670f33026b558"
DIAGLOG_SHA = "0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96"
SUMMARY_SHA = "2a4f91dfcdd6bc1bdc47b3b0b65063377e305b84bcc0053881e4a627d8c0c35b"
COPYLOG_SHA = "9b63a003f4dc652038269ddaede7c5e9c1cdcdb0201b06ec81b87b46ce7e3e1f"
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
ATTESTATION = """PRIMARY ATTESTATION — step-58 evidence-round-1 checkpoint pair (N=58/r=1/n=1/3; candidate unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 35016620fc9544b85d6c252cecfea429d8cba6028095ad8a66820fbcdad33da7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2784425/2784425; mtimes 2026-12-28 08:17:23 +0500 / 08:17:23 +0500.
- Git: ahead 27 (steps 31–57 local commits, not pushed); only status file modified-uncommitted; no step-58 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 35016620…cdad33da7, superseding e7a9f8ec… pair.

Proceed with recheck of step 58 (evidence round): exactly one isolated run on the unchanged adapter/native with an exception whose Message read throws a second exception — conversion interrupted at Message read, no normal native return recorded; previously proven variants were NOT repeated. Whether this bounds the unified-containment claim is for CHECK to determine. No commit before acceptance; no push/PR without fresh approval."""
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
LIMITS = """
## Recheck scope and known limits (judge transparently)
- Recheck scope is the UNCHANGED frozen Step 58 candidate at N=58/r=1/n=1/3 (candidate pins re-verified at this packaging against `check-receipt-step58-ready.md` sha256 `b38915eb3b07568d10705ab035dc2e4fb68163c7aebed2c9d36ba4cdcf97e169`) plus the evidence-only round-1 diagnostic bound below. No corrective edits were made in round 1; the generated adapter, native library and counters are unchanged (bindings of 17 candidate artifacts identical before/after the diagnostic run, hash rows in `evidence-round1/logs/bindings-before.log` / `bindings-after.log`).
- Prior CHECK r1 (literal above) was `not accepted`: `105-SYNC-CONTAIN-1` met, `105-SYNC-CONTAIN-2` unverified blocking (virtual `Exception.get_Message` inside the handler before returning fault 1; actual outcome for a throwing Message getter unobserved), `105-SYNC-CONTAIN-3` met, compatibility confirmed within the step. Round 1 was evidence gathering only, per that route; the recheck verdict belongs to CHECK.
- Round-1 exact outcome (evidence report + full run log verbatim above): exactly ONE isolated run (seed 41) on the unchanged generated adapter (`UnifiedFaultGenerated.dll` sha256 `19aa7d2b…`, referenced directly, copy hash matched) and unchanged `libunifiedfault.so` (sha256 `499d408d…`, via candidate-build LD_LIBRARY_PATH), with only the callback body substituted by evidence-only `DiagProbe.BadMessageAdjust`. The callback threw ordinary `BadMessageException` whose overridden `Message` getter printed `DIAG_MESSAGE_GETTER_ATTEMPT` and threw a second ordinary `InvalidOperationException` (`second-exception-from-Message-getter-step58-diag`) when read by the handler's catch-block diagnostic (generated `ManagedCaller.cs:89`). The process then terminated by SIGABRT (factual exit `-6`, stderr `Unhandled exception` with stack `get_Message` → `ContainedAdjust`); NO `CALLBACK_ADAPTER_CATCH` fault conversion line, NO native stages 12/13, NO LINK5 native return, NO caller refusal, NO cleanup and NO RESULT were recorded in this diagnostic run. The interruption is distinguished by trace+stack, not by exit code alone; no containment is claimed from the exit code. Previously proven Format/InvalidOperation variants were NOT repeated in round 1.
- Whether this diagnostic outcome bounds the unified-containment claim under `105-SYNC-CONTAIN-2` (common handler must carry an ordinary callback exception to fault even when reading the exception's own diagnostics throws) is for recheck CHECK to determine; DO prejudges no verdict. Limits of the round-1 evidence: one diagnostic exception type with one throwing getter, one Message read in the handler's diagnostic print, single thread/process/machine/runtime; other throwing diagnostic accessors (`StackTrace`/`ToString`), fatal process failures, other ABI paths, general CLR lowering, async paths, concurrent release/ABA and forced-GC cleanup were not exercised and are not claimed. #105 whole remains open.
- Round-1 freeze-log disclosure (verified at this packaging): `evidence-round1/logs/external-checkpoint-copy-freeze58-round1.log` (sha256 `9b63a003f4dc652038269ddaede7c5e9c1cdcdb0201b06ec81b87b46ce7e3e1f`) binds `sha_src=35016620fc9544b85d6c252cecfea429d8cba6028095ad8a66820fbcdad33da7` with `cp_exit=0`/`cmp_exit=0`; it was written after the round-1 evidence report in the same evidence dispatch and is not a frozen-candidate pin. `evidence-round1/freeze_round1_status58.py` and `copy_checkpoint_freeze58_round1.py` are round-1 status/copy packaging (post-candidate); this receipt's builder `evidence-round1/make_ready58_recheck.py` is post-round-1 packaging. Originals bound by hash below (step1 receipt + scout-104/105 snapshots) and the frozen PLAN were verified unchanged at packaging.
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
    if sha(IN) != READY_SHA:
        errs.append(f"ready receipt sha {sha(IN)}")
    if sha(PLAN) != PLAN_SHA:
        errs.append("plan sha")
    for p, want in ORIGINALS:
        if not os.path.isfile(p) or sha(p) != want:
            errs.append(f"original pin mismatch {p}")
    evrep_p = EV + "/evidence-report-step58-round1.md"
    diaglog_p = EV + "/runs/run-diag-seed41-badmessage.log"
    summary_p = EV + "/logs/diag-summary.log"
    copylog_p = EV + "/logs/external-checkpoint-copy-freeze58-round1.log"
    for p, want in [(evrep_p, EVREP_SHA), (diaglog_p, DIAGLOG_SHA), (summary_p, SUMMARY_SHA), (copylog_p, COPYLOG_SHA)]:
        if not os.path.isfile(p) or sha(p) != want:
            errs.append(f"evidence pin mismatch {p}")
    # bindings rows identical (skip header line 1: UTC/label only)
    def binding_rows(path):
        lines = open(path, encoding="utf-8").read().splitlines()
        return [ln for ln in lines[1:] if ln.strip()]
    try:
        if binding_rows(EV + "/logs/bindings-before.log") != binding_rows(EV + "/logs/bindings-after.log"):
            errs.append("bindings rows differ")
    except FileNotFoundError:
        errs.append("bindings logs missing")
    fl = open(copylog_p, encoding="utf-8").read() if os.path.isfile(copylog_p) else ""
    if f"sha_src={PAIR_SHA}" not in fl or "cp_exit=0" not in fl or "cmp_exit=0" not in fl:
        errs.append("round1 copy log does not bind attested pair")
    status_text = open(STATUS, encoding="utf-8").read()
    if EVREP_SHA not in status_text or DIAGLOG_SHA not in status_text:
        errs.append("status does not bind round1 evidence hashes")
    ready = open(IN, encoding="utf-8").read()
    if ready.splitlines()[-1] != "<!-- end CHECK handoff -->":
        errs.append("ready receipt last line")
    pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", ready, re.M)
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
    if check_md.rstrip() not in ready:
        errs.append("check.md not verbatim in ready receipt")
    if plan_text.rstrip() not in ready:
        errs.append("plan not verbatim in ready receipt")
    secs = []
    for h in CODER_HEADINGS:
        secs.append(extract(CODER, h))
    for h in DOTNET_HEADINGS:
        secs.append(extract(DOTNET, h))
    for s in secs:
        if s.rstrip() not in ready:
            errs.append(f"section not verbatim in ready receipt: {s.splitlines()[0]}")
    if errs:
        print("HOLD mismatch:", errs[:20], file=sys.stderr)
        return 1
    marker = "===== pdca references/check.md ====="
    assert marker in ready
    body_start = ready.index(marker)
    limits_start = ready.index("\n## Ready scope and known limits")
    body = ready[body_start:limits_start].rstrip() + "\n"
    endm = "<!-- end CHECK handoff -->"
    pin_lines = "\n".join(f"- {rel} {h}" for rel, h in pins)
    evrep_text = open(evrep_p, encoding="utf-8").read()
    diaglog_text = open(diaglog_p, encoding="utf-8").read()
    summary_text = open(summary_p, encoding="utf-8").read()
    orig_block = ("Originals bound unchanged at packaging (exact hashes re-verified by make_ready58_recheck.py): "
                  + "; ".join(f"{os.path.basename(p)} sha256 {w}" for p, w in ORIGINALS)
                  + "; frozen PLAN sha256 " + PLAN_SHA
                  + "; prior ready receipt check-receipt-step58-ready.md sha256 " + READY_SHA + " (unchanged input).\n")
    header = """# CHECK receipt — Step 58 RECHECK READY (evidence round 1; freeze pair attested by primary)
READY for independent recheck CHECK: the evidence-round-1 checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/plan/originals/frozen ready receipt, every candidate pin carried in it, round-1 evidence bindings (candidate unchanged) and verbatim sections before assembling this receipt (mismatch would hold packaging). Counters N=58/r=1/n=1/3 unchanged. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no edits.

## Primary attestation (literal, supplied by driver)

"""
    text = (header + ATTESTATION + "\n\n"
            + "## Prior CHECK r1 (literal, supplied by driver)\n\n" + CHECK_R1 + "\n\n"
            + "## Evidence round 1 — diagnostic evidence (verbatim)\n\n"
            + f"### evidence-report-step58-round1.md (verbatim, sha256 {EVREP_SHA})\n\n" + evrep_text.rstrip() + "\n\n"
            + f"### runs/run-diag-seed41-badmessage.log (verbatim, sha256 {DIAGLOG_SHA})\n\n" + diaglog_text.rstrip() + "\n\n"
            + f"### logs/diag-summary.log (verbatim, sha256 {SUMMARY_SHA})\n\n" + summary_text.rstrip() + "\n\n"
            + "## Candidate identity pins (verified at packaging against the unchanged frozen candidate)\n\n"
            + pin_lines + "\n\n" + orig_block + "\n"
            + body + LIMITS + "\n<!-- end CHECK handoff -->\n")
    assert text.splitlines()[-1] == endm
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    assert ATTESTATION in text
    assert CHECK_R1 in text
    assert evrep_text.rstrip() in text
    assert diaglog_text.rstrip() in text
    assert summary_text.rstrip() in text
    for s in secs:
        assert s.rstrip() in text, s.splitlines()[0]
    for rel, expected in pins:
        assert expected in text, rel
    for p, want in ORIGINALS:
        assert want in text, p
    assert COPYLOG_SHA in text
    if sha(STATUS) != status_pre:
        print("HOLD: status changed during packaging", file=sys.stderr)
        return 1
    open(OUT, "w", encoding="utf-8").write(text)
    disk = open(OUT, encoding="utf-8").read()
    assert disk == text and disk.splitlines()[-1] == endm
    assert sha(STATUS) == PAIR_SHA
    assert sha(IN) == READY_SHA
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True pins_verified={len(pins)} coder_sections={len(CODER_HEADINGS)} dotnet_sections={len(DOTNET_HEADINGS)} pair_sha={PAIR_SHA} status_unchanged=True candidate_unchanged=True")
    return 0

if __name__ == "__main__":
    sys.exit(main())
