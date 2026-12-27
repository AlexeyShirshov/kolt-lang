#!/usr/bin/env python3
"""Step 7 sketch verification (DO evidence only, not CHECK).

Checks in place: worktree root/HEAD/branch, frozen boundary PLAN and accepted
source hashes, required 104-IR-TEXT/A/D/Q content, intrinsic coverage,
model OWN-* references resolving in the accepted Step 6 model, internal
.pdca reference existence, and substantive sketch ordering/liveness facts
inside the fenced pre-lowering block (%expected defined before coro.save,
submit and suspend; %seed used only as its operand; success validation reads
the copied byte via the adapter placeholder and does not use %buf).
Writes logs/verify-sketch-step7.log; exit 0 iff all checks pass.
No product files are changed and no verifier/lowering/execution claim is made.
"""
import datetime
import hashlib
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP7 = WT + "/.pdca/issue-104-105/rv1/step7"
SKETCH = STEP7 + "/ir-text-sketch-104.md"
MODEL = WT + "/.pdca/issue-104-105/rv1/step6/ownership-model-104.md"
LOG = STEP7 + "/logs/verify-sketch-step7.log"
EXPECTED_HEAD = "69e34047f8ea742ac5f383f864d3717742fce75a"
EXPECTED_ROOT = WT

CITED = {
    ".pdca/issue-104-105/rv1/plan-step7-boundary.md":
        "aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352",
    ".pdca/issue-104-105/rv1/check-receipt-step1-ready.md":
        "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    ".pdca/issue-104-105/rv1/scout-issue-104.md":
        "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    ".pdca/issue-104-105/rv1/scout-issue-105.md":
        "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    ".pdca/issue-104-105/rv1/step6/ownership-model-104.md":
        "404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499",
    ".pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step7.log":
        "3d1413864c3062e24d9a876fcde7fa0a8ebcb49f969dc0edc2437ef03f27b972",
}

INTRINSICS = [
    "llvm.coro.id", "llvm.coro.size.i32", "llvm.coro.begin", "llvm.coro.alloc",
    "llvm.coro.save", "llvm.coro.suspend", "llvm.coro.resume", "llvm.coro.destroy",
    "llvm.coro.done", "llvm.coro.free", "llvm.coro.end", "llvm.coro.promise",
    "llvm.coro.frame",
]

REQUIRED = [
    "104-IR-TEXT-1", "104-IR-TEXT-2", "104-IR-TEXT-3",
    "## Краткий ответ", "## Минимальный пример", "## Допущения эскиза",
    "## Эскиз IR до lowering", "## Обязанности вне блока IR",
    "## Хронология одного чтения", "## Какое значение живёт через приостановку",
    "## Роли coroutine intrinsics", "## Разделение фактов IR и обязанностей вне IR",
    "## Документированные свойства LLVM", "## Вопросы будущей верификации",
    "## Соответствие критериям шага 7",
    "%expected", "%seed", "yield_confirmed", "submit_rejected", "transition_claim",
    "не является сгенерированным модулем", "не является входом для lowering",
    "https://llvm.org/docs/Coroutines.html", "/websites/llvm",
    "9473043886ede9b11d13ca68559999ec3442d49f745c9b49868cc3b5b3ef4577",
] + [f"A{i}" for i in range(1, 12)] \
  + [f"D{i}" for i in range(1, 13)] \
  + [f"Q{i}" for i in range(1, 11)] \
  + INTRINSICS

FORBIDDEN = [
    "модуль успешно верифицирован", "IR после lowering получен",
    "скомпилированный объект получен", "выполнение корутины доказано",
    "native run выполнен успешно", "lowering выполнен успешно",
]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def git(args):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def main():
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc_root, root, _ = git(["rev-parse", "--show-toplevel"])
    rc_head, head, _ = git(["rev-parse", "HEAD"])
    rc_branch, branch, _ = git(["branch", "--show-current"])
    text = open(SKETCH, encoding="utf-8").read()
    model_text = open(MODEL, encoding="utf-8").read()
    missing = [s for s in REQUIRED if s not in text]
    forbidden_hit = [s for s in FORBIDDEN if s in text]

    cited_rows = []
    cited_ok = True
    for rel, expected in CITED.items():
        actual = sha(os.path.join(WT, rel))
        ok = actual == expected
        in_sketch = expected in text
        cited_rows.append((rel, expected, actual, ok, in_sketch))
        cited_ok = cited_ok and ok and in_sketch

    own_refs = sorted(set(re.findall(r"OWN-[RIU]\d+", text)))
    own_missing_in_model = [r for r in own_refs if r not in model_text]

    pdca_refs = sorted(set(m.rstrip("`.,:;)") for m in re.findall(r"\.pdca/[^\s`]+", text)))
    missing_refs = [r for r in pdca_refs if not os.path.exists(os.path.join(WT, r))]

    # Substantive ordering/liveness checks inside the fenced sketch body.
    body = ""
    m = re.search(r"```llvm\n(.*?)```", text, re.S)
    if m:
        block = m.group(1)
        di = block.find("define ptr @suspend_read_sketch")
        body = block[di:] if di >= 0 else ""
    def pos(sub, start=0):
        return body.find(sub, start)
    p_expected = pos("%expected = add i32 %seed, 41")
    p_save = pos("%save = call token @llvm.coro.save")
    p_submit = pos("call i32 @adapter_submit_read")
    p_suspend = pos("%s = call i8 @llvm.coro.suspend(token %save, i1 false)")
    p_resume_label = pos("\nresume.after_suspend:")
    p_validate = pos("\nvalidate.success:")
    p_final = pos("%sf = call i8 @llvm.coro.suspend(token none, i1 true)")
    p_cleanup = pos("\ncleanup:")
    p_end = pos("coro.end(ptr %hdl")
    order_ok = (0 <= p_expected < p_save < p_submit < p_suspend
                < p_resume_label < p_validate < p_final < p_cleanup < p_end)
    seed_uses = body.count("%seed")
    validate_slice = body[p_validate:p_final] if 0 <= p_validate < p_final else ""
    copied_ok = "@adapter_copied_first_byte" in validate_slice and "%buf" not in validate_slice
    switch_ok = ("i8 0, label %resume.after_suspend" in body
                 and "i8 1, label %cleanup" in body
                 and "i8 0, label %final.trap" in body)
    fence_count = text.count("```")
    fences_ok = fence_count % 2 == 0 and fence_count >= 4

    ok = (rc_root == 0 and root == EXPECTED_ROOT and rc_head == 0
          and head == EXPECTED_HEAD and branch == "experiment/104-105-native-async"
          and not missing and not forbidden_hit and cited_ok
          and not own_missing_in_model and not missing_refs
          and order_ok and seed_uses == 2 and copied_ok and switch_ok and fences_ok)
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("# Step 7 sketch verification (DO evidence only; verdict belongs to CHECK)\n")
        fh.write(f"recorded_utc={now}\n")
        fh.write(f"root={root} (exit {rc_root}) expected={EXPECTED_ROOT}\n")
        fh.write(f"head={head} (exit {rc_head}) expected={EXPECTED_HEAD}\n")
        fh.write(f"branch={branch} (exit {rc_branch})\n")
        fh.write(f"sketch={SKETCH} sha256={sha(SKETCH)} bytes={os.path.getsize(SKETCH)}\n")
        fh.write(f"required_strings={len(REQUIRED)} missing={missing!r}\n")
        fh.write(f"forbidden_affirmative_claims_found={forbidden_hit!r}\n")
        fh.write("cited_sources:\n")
        for rel, expected, actual, hok, in_sketch in cited_rows:
            fh.write(f"  {rel} cited={expected} actual={actual} hash_ok={hok} cited_in_sketch={in_sketch}\n")
        fh.write(f"own_refs_in_sketch={own_refs!r} missing_in_model={own_missing_in_model!r}\n")
        fh.write(f"pdca_refs_checked={len(pdca_refs)} missing_refs={missing_refs!r}\n")
        fh.write("substantive_sketch_checks:\n")
        fh.write(f"  order_expected<save<submit<suspend<resume_label<validate<final<cleanup<end: {order_ok} "
                 f"(pos {p_expected},{p_save},{p_submit},{p_suspend},{p_resume_label},{p_validate},{p_final},{p_cleanup},{p_end})\n")
        fh.write(f"  seed_uses_in_body={seed_uses} (expected 2: argument + %expected operand; no seed use after suspend check)\n")
        fh.write(f"  validate_success_reads_copied_byte_and_not_buf: {copied_ok}\n")
        fh.write(f"  switch_arms_present: {switch_ok}\n")
        fh.write(f"  fence_markers={fence_count} balanced={fences_ok}\n")
        fh.write(f"VERIFY_RESULT={'PASS' if ok else 'FAIL'}\n")
        fh.write("note: source-bound text checks only; no verifier, lowering, compilation or execution claim\n")
    print(f"verify_exit={0 if ok else 1} missing={missing!r} forbidden={forbidden_hit!r} "
          f"cited={len(cited_rows)} own_refs={len(own_refs)} own_missing={own_missing_in_model!r} "
          f"missing_refs={missing_refs!r} order_ok={order_ok} seed_uses={seed_uses} "
          f"copied_ok={copied_ok} sketch_sha256={sha(SKETCH)} log={LOG}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
