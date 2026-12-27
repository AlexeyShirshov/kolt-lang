#!/usr/bin/env python3
import datetime, hashlib, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
EXP={
 STEP+"/observation-step16.md":"d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0",
 STEP+"/observation-step16-n1-superseded.md":"0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf",
 STEP+"/do-report-step16.md":"8bc213e15de6eca31b94c1d41f5849f6646eaff10f17938cbfaec45101b859a8",
 STEP+"/src/host.cpp":"f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f",
 STEP+"/build/run-001/o0.o":"ea72e7f681bb77f4d827dabde4b16a14270cffc4a1c96f82f990c64af258fd05",
 STEP+"/build/run-001/o2.o":"b711a61c655b1b2fe92036e0d38356441a85caa699fed7072cc642de793aa401",
 STEP+"/check-report-step16-r1.md":"48f7333f6f7942420b67573c4782b7eba3ab125884d144274f4c4315b6d7bd41",
 STEP+"/check-clarification-step16-r1.md":"0c510cc911f741e5d4ee75ce9b4eed930f567c0c575e9ffd4aa10531b1a49909",
}
for p,exp in EXP.items(): assert sha(p)==exp, f"drift {p}: {sha(p)}"
s=open(P).read()
now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
SES="ses_d484ed11affeCbGBy5MbeHk0pF"
def rep(old,new):
    global s
    assert old in s, "missing: "+old[:120]
    assert s.count(old)==1, f"not unique ({s.count(old)}): "+old[:120]
    s=s.replace(old,new,1)
# 1 Steps index
rep("credited: FROZEN pending attestation (host sha256 f545ec64…781f; runs 001–003 PASS 118/118; verify 45/45;",
    "credited: CORRECTED FROZEN pending attestation (corrective n=2 for 104-DIRECT-OPT-2/free-path-attribution: observation-step16.md corrected sha256 d6c95384…81e0, previous n=1 snapshot 0420a4fa…cdf preserved as observation-step16-n1-superseded.md; product/IR/objects/logs unchanged, no new runs; host sha256 f545ec64…781f; runs 001–003 PASS 118/118; verify 45/45; first CHECK at n=1/3 not accepted DIRECT-OPT-2;")
rep("→ verdict: pending → evidence: .pdca/issue-104-105/rv1/step16/ (overlay pdca-coder)",
    "→ verdict: pending new CHECK (first CHECK ses_d48479016ffendUnZECTlefGF6 not accepted at N=16/r=1/n=1/3; clarification Q2 yes) → evidence: .pdca/issue-104-105/rv1/step16/ (check-report-step16-r1.md; check-clarification-step16-r1.md; overlay pdca-coder)")
# 2 DO result header + observation hash inside
rep("Кандидат заморожен (pending attestation + CHECK): .pdca/issue-104-105/rv1/step16/do-report-step16.md (sha256 e4bd292bed2672dd942c282595cbd94659502c25e280c6139c4f870bbba451b1).",
    "Исправленный кандидат заморожен при n=2 (pending attestation + новый CHECK): .pdca/issue-104-105/rv1/step16/do-report-step16.md (sha256 8bc213e15de6eca31b94c1d41f5849f6646eaff10f17938cbfaec45101b859a8; раздел «Корректирующий DO (n=2)» — привязка к исправленному наблюдению). Исходный кандидат n=1 (observation sha256 0420a4fa…cdf) отклонён первым CHECK только по атрибуции освобождения в сравнительном отчёте; продукт/IR/объекты/бинарники/fixture/сырые логи неизменны, новых прогонов нет.")
rep("step16/observation-step16.md (sha256 0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf;",
    "step16/observation-step16.md (sha256 d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0; исправленная атрибуция освобождения: на измеренном успешном пути .resume обходит освобождение в обоих вариантах, кадр освобождается последующим .destroy того же handle; прежний снимок n=1 sha256 0420a4fa…cdf — observation-step16-n1-superseded.md;")
# 3 CHECK record
rep("not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
    "CHECK выполнен (ses_d48479016ffendUnZECTlefGF6; припинован дословно: .pdca/issue-104-105/rv1/step16/check-report-step16-r1.md, sha256 48f7333f6f7942420b67573c4782b7eba3ab125884d144274f4c4315b6d7bd41): вердикт `not accepted` при N=16/r=1/n=1/3 — 104-DIRECT-OPT-1 met, 104-DIRECT-OPT-2 unmet (находка 104-DIRECT-OPT-2/free-path-attribution confirmed: observation:220–222 ошибочно атрибутировал освобождение O0 в resume), 104-DIRECT-OPT-3 met, изоляция/совместимость/Git/checkpoint met. Уточнение того же checker'а припинено дословно (check-clarification-step16-r1.md sha256 0c510cc911f741e5d4ee75ce9b4eed930f567c0c575e9ffd4aa10531b1a49909): Q1 — нет, Q2 — да (корректирующий DO обязательного результата, не дополнение; прежнее «счётчики не меняются» отозвано), маршрут CHECK → корректирующий DO → новый CHECK, новых прогонов не требуется. Новый CHECK по исправленному кандидату pending; ready receipt до primary attestation corrective freeze-пары не выпускается.")
# 4 Defect history
rep("none (шаг 16 открыт; история дефектов шагов 1–15 сохранена выше и в Campaign state)",
    "`104-DIRECT-OPT-2/free-path-attribution` | observed N=16/r=1/n=1 (first CHECK r1, confirmed; no earlier fix/recurrence — key absent from status history before correction) | fixes applied: 1 (n=2 corrective DO: observation-step16.md corrected free-path attribution + do-report binding only; observation-step16-n1-superseded.md preserves previous snapshot) | evidence: step16/check-report-step16-r1.md (sha256 48f7333f…bd41); step16/check-clarification-step16-r1.md (sha256 0c510cc9…0909); step16/logs/run-step16-run-001.log:595–615,670–695,1155–1160 | last recurrence: none; escalation: n/a (first fix, pending new CHECK)")
# 5 Changed files append
rep("- .pdca/issue-104-105/rv1/step16/probes/* → exploratory каталоги opt/smoke проб (вне кандидата)",
    """- .pdca/issue-104-105/rv1/step16/probes/* → exploratory каталоги opt/smoke проб (вне кандидата)
- .pdca/issue-104-105/rv1/step16/observation-step16.md → исправлен корректирующим DO n=2 (только атрибуция освобождения кадра, строки 220–222 прежней нумерации: измеренный .resume обходит освобождение, освобождает .destroy); observation-step16-n1-superseded.md → сохранённый прежний снимок отчёта n=1 (sha256 0420a4fa…cdf, без изменений)
- .pdca/issue-104-105/rv1/step16/{check-report-step16-r1.md, check-clarification-step16-r1.md, check-clarification-step16-ready.md} → припиненные дословно первый CHECK (not accepted, ses_d48479016ffendUnZECTlefGF6), его уточнение Q1/Q2 и clarification-пакет (bookkeeping, кандидат-продукт без изменений)
- .pdca/issue-104-105/rv1/step16/do-report-step16.md → привязка к исправленному наблюдению + раздел корректирующего DO n=2 (ошибочная атрибуция в файле отсутствовала)
- .pdca/issue-104-105/rv1/step16/{advance_status.py, freeze_correct_status.py, copy_checkpoint_correct.py} → corrective advance/freeze/checkpoint-скрипты (bookkeeping only)""")
# 6 Git state
rep("modified this dispatch (Step 16 opening+freeze), tracked в HEAD 978340b2195bb5cee1ff4d907aa5d6066cce2027 как принятый шаг 15",
    "modified this dispatch (Step 16 opening+original freeze+corrective freeze n=2), tracked в HEAD 978340b2195bb5cee1ff4d907aa5d6066cce2027 как принятый шаг 15")
rep("freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step16.log); status после копии не изменяется до свежей primary attestation freeze-пары; ready CHECK receipt только после аттестации.",
    "original freeze-пара аттестована primary (sha256 7d06bb25…02a4ffe4, cmp exit 0, 594844/594844; лог: logs/external-checkpoint-copy-freeze-step16.log) и superseded для исправленного кандидата; corrective freeze-копия этого status в designated external path выполняется после этой финальной corrective-записи (лог: logs/external-checkpoint-copy-corrective-step16.log); status после копии не изменяется до свежей primary attestation corrective-пары; ready receipt только после аттестации; коммита шага 16 до принятия новым CHECK нет.")
# 7 Checkpoint disposition
rep("кандидат FROZEN pending attestation в .pdca/issue-104-105/rv1/step16/ (host sha256 f545ec64…781f; runs 001–003 PASS 118/118; verify 45/45); freeze-пара — refresh финального status сразу после этой записи, ready receipt только после primary attestation, коммита до независимого CHECK нет.",
    "исправленный кандидат FROZEN pending attestation при n=2 в .pdca/issue-104-105/rv1/step16/ (observation исправлен sha256 d6c95384…81e0, прежний снимок 0420a4fa…cdf сохранён; host/IR/объекты/логи неизменны, новых прогонов нет; первый CHECK n=1 not accepted по DIRECT-OPT-2/free-path-attribution, фикс 1 применён); corrective freeze-пара — refresh финального status сразу после этой записи, ready receipt только после primary attestation, коммита до принятия новым CHECK нет.")
# 8 External tail append
rep("Step16-freeze refresh этого диспетча: копия финального freeze status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-freeze-step16.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, reliance до аттестации нет, status после копии не изменяется.",
    "Step16-freeze refresh этого диспетча: копия финального freeze status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-freeze-step16.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, reliance до аттестации нет, status после копии не изменяется. Freeze-пара затем ATTESTED primary (sha256 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4 на обеих копиях, cmp exit 0, 594844/594844; mtimes 2026-12-27 18:36:05 +0500 / 18:36:12 +0500; log: logs/external-checkpoint-copy-freeze-step16.log) — против неё выполнен первый CHECK (not accepted, DIRECT-OPT-2/free-path-attribution); corrective-freeze пара шага 16 будет новым refresh'ом финального corrected status после corrective-записи, аттестация PENDING primary, reliance до неё нет.")
# 9 Decisions append
dec_tail="шаг 16 authorized NOT opened, successor locator .pdca/issue-104-105/rv1/step16/; кода/тестов/коммита в этом boundary-диспетче нет, дерево чистое на HEAD 978340b2195bb5cee1ff4d907aa5d6066cce2027 до этой записи, живых handles нет (manual)."
rep(dec_tail, dec_tail+" Корректирующий DO шага 16 (n=2): первый CHECK при n=1/3 отклонил кандидата только по атрибуции освобождения в обязательном сравнительном отчёте (ключ 104-DIRECT-OPT-2/free-path-attribution, confirmed, первое возникновение); уточнение checker'а Q1 — нет, Q2 — да (существенная коррекция отчёта, не дополнение; прежнее «счётчики не меняются» отозвано); попытка продвинута 1/3 → 2/3 при старте коррекции, N/r неизменны; исправлены только observation-строки атрибуции и привязка в do-report, продукт/IR/объекты/логи без изменений и без новых прогонов; новый CHECK после primary attestation corrective freeze-пары.")
# 10 Progress rows
tail="no C++/IR/object/binary/fixture/raw-log changes, no new runs, preserved raw evidence reused | .pdca/status/issue-104-105.md (§Step 16); step16/check-clarification-step16-r1.md"
assert s.count(tail)==1, s.count(tail)
rows=(f"\n{now} | DO | r1 | n=2 | first fix applied for 104-DIRECT-OPT-2/free-path-attribution (corrective DO, no new runs): observation-step16.md free-path attribution corrected — on the measured success path .resume bypasses the free in both variants and the frame is freed by the subsequent .destroy of the same handle (O0 dyn.free path of .destroy; O2 simplified .destroy), bound to preserved run-step16-run-001.log:595–615,670–695 (disassembly) and :1155–1160 (resume_end→destroy→frame_free_classified matched=1 trace); do-report-step16.md binding actualized only (no erroneous attribution there); previous report snapshot preserved unchanged as observation-step16-n1-superseded.md sha256 0420a4fa…cdf; C++/IR/objects/binaries/fixture/raw logs hash-unchanged (host f545ec64…, o0.o ea72e7f6…, o2.o b711a61c…, run-001 log f186f1fd…); corrected candidate FROZEN pending fresh primary attestation of corrective freeze pair; status unchanged after copy until attestation; new CHECK pending, no ready receipt before attestation, no commit/push/PR | step16/observation-step16.md (sha256 d6c95384…81e0); step16/observation-step16-n1-superseded.md; step16/do-report-step16.md (sha256 8bc213e1…59a8); step16/check-report-step16-r1.md; step16/check-clarification-step16-r1.md; logs/external-checkpoint-copy-corrective-step16.log (written at copy)")
s=s.replace(tail,tail+rows,1)
open(P,"w").write(s)
print(f"corrective-frozen step16 utc={now} bytes={len(s.encode())}")
