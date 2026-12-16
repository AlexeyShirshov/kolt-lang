#!/usr/bin/env python3
"""Observe the direct route against the same-source #61 model on fixture groups.

This additive runner builds matched current adapter→bir2cir→ilemit controls for
single-file positive fixtures, compares emitted metadata and executions, and
records matched binding diagnostics for invalid fixtures. Multi-file and
separate-compilation controls remain grouped (never flattened).
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "tests/semantic-core"
FIXTURES = HERE / "fixtures"
OUT = Path(os.environ["S5_EVIDENCE"]).resolve()
ATTEMPT_ROOT = Path(os.environ.get(
    "S5_ATTEMPT_ROOT", str(OUT / "attempts/attempt-unassigned")
)).resolve()
RUN_PREFIX = os.environ.get("S5_RUN_PREFIX", "S5-M")
CORE = ROOT / "build/semantic-core/Kolt.Semantic.dll"
REFS_FILE = ROOT / "build/semantic-core/clr-fixture/compile-refs.txt"
REFS = ";".join(line.strip() for line in REFS_FILE.read_text().splitlines() if line.strip())
RUNTIME_REFS = ";".join([
    str(ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll"),
    str(ROOT / "build/clr-stdlib-rt/dll/Kolt.Stdlib.dll"),
])
BIR2CIR = ROOT / "build/bir2cir-bin/bir2cir.dll"
ILEMIT = ROOT / "build/ilemit-bin/ilemit.dll"
RUNS = ATTEMPT_ROOT / "runs/matrix"
ART = ATTEMPT_ROOT / "artifacts/matrix"
RUNS.mkdir(parents=True, exist_ok=True)
ART.mkdir(parents=True, exist_ok=True)
CONTROL_ROOT = ART / "current-control"
CONTROL_ROOT.mkdir(parents=True, exist_ok=True)
GROUPS = [
    "positive", "negative", "clr/positive", "clr/negative",
    "step12/positive", "step12/negative", "step15/positive",
    "step15/negative", "upstream",
]
DIAG = re.compile(r"^DIAGNOSTIC id=(\S+) severity=(\S+) span=(\S+).*? message=(.*)$", re.M)
DIAG_FULL = re.compile(
    r"^DIAGNOSTIC id=(\S+) severity=(\S+) span=(\S+) location=(\S+) message=(.*)$",
    re.M,
)
records: list[dict[str, object]] = []
seq = 0


def run(label: str, args: list[str], log: Path) -> int:
    global seq
    seq += 1
    env = os.environ.copy()
    env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    env["DOTNET_NOLOGO"] = "1"
    env["DOTNET_GCHeapHardLimit"] = "0x80000000"
    env["DOTNET_gcServer"] = "0"
    proc = subprocess.run(args, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True)
    log.write_text(proc.stdout)
    records.append({
        "id": f"{RUN_PREFIX}{seq:03d}", "label": label, "phase": "DO",
        "attempt": ATTEMPT_ROOT.name, "argv": args,
        "cwd": str(ROOT), "exit": proc.returncode, "log": str(log.relative_to(OUT)),
        "log_sha256": hashlib.sha256(log.read_bytes()).hexdigest(),
        "expected_negative": (
            "intentional placeholder mismatch used to capture current-control return value"
            if label.endswith("-control-exec") else None
        ),
    })
    return proc.returncode


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


RUNNER_OUT = ART / "runner"
runner_build_log = RUNS / "stage1-runner-build.log"
runner_rc = run("stage1-runner-build", [
    "dotnet", "build", str(HERE / "stage1-runner/Stage1Runner.csproj"),
    "-c", "Release", "-o", str(RUNNER_OUT), "-v", "q", "--nologo",
    f"-p:BaseIntermediateOutputPath={ART / 'runner-obj'}/",
    f"-p:BaseOutputPath={ART / 'runner-bin'}/",
], runner_build_log)
if runner_rc != 0:
    raise SystemExit("stage1 runner build failed; see " + str(runner_build_log))
RUNNER = RUNNER_OUT / "Stage1Runner.dll"


for group in GROUPS:
    for source in sorted((FIXTURES / group).glob("*.kolt")):
        relative = source.relative_to(FIXTURES).as_posix()
        key = relative.replace("/", "__").removesuffix(".kolt")
        case_dir = ART / key
        case_dir.mkdir(parents=True, exist_ok=True)
        no_refs = relative == "clr/negative/no-compile-refs.kolt"
        base = ["dotnet", str(CORE), str(source)]
        if not no_refs:
            base += ["--compile-refs", REFS]

        model_log = RUNS / f"{key}-model.log"
        model_rc = run(f"{key}-model", base, model_log)
        model_text = model_log.read_text()
        model_diags = DIAG.findall(model_text)
        candidate = base + ["--experimental-direct-pe", str(case_dir / "direct.dll")]
        direct_log = RUNS / f"{key}-direct.log"
        direct_rc = run(f"{key}-direct", candidate, direct_log)
        direct_text = direct_log.read_text()
        direct_diags = DIAG.findall(direct_text)
        exec_count = 0
        refusal = None
        if model_rc == 0:
            if model_diags:
                raise SystemExit(f"{relative}: successful #61 model emitted diagnostics")
            # Every valid single-source case receives a matched, fresh current #61
            # adapter→bir2cir→ilemit control, including cases explicitly unsupported
            # by the direct slice.
            control = CONTROL_ROOT / key
            control.mkdir(parents=True, exist_ok=True)
            bir = control / "model.bir.json"
            control_model_log = RUNS / f"{key}-control-adapter.log"
            if run(f"{key}-control-adapter", base + ["--emit-bir", str(bir)], control_model_log) != 0:
                raise SystemExit(f"{relative}: current #61 adapter failed")
            cir_dir = control / "cir"
            control_bir2cir_log = RUNS / f"{key}-control-bir2cir.log"
            if run(f"{key}-control-bir2cir", [
                "dotnet", str(BIR2CIR), str(cir_dir), "--compile-refs", REFS, str(bir)
            ], control_bir2cir_log) != 0:
                raise SystemExit(f"{relative}: current #61 bir2cir failed")
            cir_files = sorted(str(p) for p in cir_dir.rglob("*.cir.json"))
            if not cir_files:
                raise SystemExit(f"{relative}: current #61 control produced zero CIR files")
            control_app = control / "app"
            control_ilemit_log = RUNS / f"{key}-control-ilemit.log"
            control_assembly = "S5Control" + str(seq + 1)
            if run(f"{key}-control-ilemit", [
                "dotnet", str(ILEMIT), str(control_app), control_assembly,
                "--compile-refs", REFS, "--runtime-refs", RUNTIME_REFS,
                "--target-framework-moniker", ".NETCoreApp,Version=v10.0", *cir_files,
            ], control_ilemit_log) != 0:
                raise SystemExit(f"{relative}: current #61 ilemit failed")
            control_pe = control_app / f"{control_assembly}.dll"
            if not control_pe.is_file() or control_pe.read_bytes()[:2] != b"MZ":
                raise SystemExit(f"{relative}: current #61 control did not emit a PE")
            import shutil
            for dependency in (
                ROOT / "build/semantic-core/clr-fixture/ref/TargetLibrary.dll",
                ROOT / "build/clr-stdlib-rt/dll/Kolt.Stdlib.dll",
            ):
                if dependency.is_file():
                    shutil.copy2(dependency, control_app / dependency.name)
            control_verify_log = RUNS / f"{key}-control-ilverify.log"
            if run(f"{key}-control-ilverify", [
                "tests/run-ilverify.sh", str(control_pe)
            ], control_verify_log) != 0:
                raise SystemExit(f"{relative}: current #61 control ILVerify failed")
            if direct_rc == 0:
                pe = case_dir / "direct.dll"
                if not pe.is_file() or pe.read_bytes()[:2] != b"MZ":
                    raise SystemExit(f"{relative}: direct success did not produce a PE")
                provenance = re.search(
                    r"^PROVENANCE producer=Kolt\.Semantic\.analyzeSources process=(\d+) compilationObject=(\d+)",
                    direct_text, re.M,
                )
                consumer = re.search(
                    r"^DIRECT_CONSUMER process=(\d+) route=experimental-direct-pe compilationObject=(\d+)",
                    direct_text, re.M,
                )
                if provenance is None or consumer is None or provenance.groups() != consumer.groups():
                    raise SystemExit(f"{relative}: direct route lacks same-process/live-compilation provenance")
                if not re.search(
                    r"DIRECT_PE .*birConstructed=false cirConstructed=false serializedIr=false "
                    r"bir2cirInvoked=false ilemitInvoked=false legacyExecutableInvoked=false",
                    direct_text,
                ):
                    raise SystemExit(f"{relative}: direct PE route lacks no-fallback evidence")
                direct_verify_log = RUNS / f"{key}-direct-ilverify.log"
                if run(f"{key}-direct-ilverify", [
                    "tests/run-ilverify.sh", str(pe)
                ], direct_verify_log) != 0:
                    raise SystemExit(f"{relative}: direct ILVerify failed")
                direct_inspect = RUNS / f"{key}-direct-inspect.log"
                control_inspect = RUNS / f"{key}-control-inspect.log"
                if run(f"{key}-direct-inspect", ["dotnet", str(RUNNER), "inspect", str(pe)], direct_inspect) != 0:
                    raise SystemExit(f"{relative}: direct metadata inspection failed")
                if run(f"{key}-control-inspect", ["dotnet", str(RUNNER), "inspect", str(control_pe)], control_inspect) != 0:
                    raise SystemExit(f"{relative}: control metadata inspection failed")
                sig_pattern = re.compile(r"^METHOD type=(\S+) name=(\S+) sig=(.*)$", re.M)
                # Compare source declarations only: the two emitters attach their own
                # compiler metadata attributes, whose synthesized constructor rows are
                # not source methods and are not required to match across emitters.
                compiler_carriers = {
                    "Kolt.Runtime.CompilerServices.KotlinTypeMetadataAttribute",
                    "Kolt.Runtime.CompilerServices.KotlinDeclarationIdentityAttribute",
                }
                direct_sigs = [row for row in sig_pattern.findall(direct_inspect.read_text())
                               if row[0] not in compiler_carriers]
                control_sigs = [row for row in sig_pattern.findall(control_inspect.read_text())
                                if row[0] not in compiler_carriers]
                if sorted(direct_sigs) != sorted(control_sigs):
                    raise SystemExit(f"{relative}: direct/control method metadata differs")
                for type_name, method_name, signature in sorted(direct_sigs):
                    params, ret = signature[1:].split("):", 1)
                    param_types = [] if not params else params.split(",")
                    if any(t not in ("System.Int32", "System.Boolean") for t in param_types):
                        continue
                    domains = []
                    for t in param_types:
                        # Avoid zero denominators for arbitrary two-Int helpers;
                        # boundary values such as Fib(0)/SumSquares(0) have their
                        # dedicated accepted S3/S4 matched-control receipts.
                        domains.append(["int:1", "int:2", "int:3", "int:5", "int:10"] if t == "System.Int32"
                                       else ["bool:false", "bool:true"])
                    import itertools
                    vectors = list(itertools.product(*domains)) if domains else [()]
                    signature_slug = re.sub(r"[^A-Za-z0-9]+", "-", signature).strip("-")
                    for vector_index, vector in enumerate(vectors):
                        argspec = list(vector)
                        probe_key = f"{key}-{method_name}-{signature_slug}-p{vector_index}"
                        control_run = RUNS / f"{probe_key}-control-exec.log"
                        control_args = [
                            "dotnet", str(RUNNER), "run", str(control_app),
                            control_pe.name, type_name, method_name, "PENDING", *argspec,
                        ]
                        # Read a control value first; runner returns 1 for the placeholder,
                        # but prints the actual result for reuse by the direct comparison.
                        control_rc = run(f"{probe_key}-control-exec", control_args, control_run)
                        match = re.search(r"^RESULT=(.*) EXPECTED=PENDING$", control_run.read_text(), re.M)
                        if match is None:
                            raise SystemExit(f"{relative}: control execution unavailable for {method_name}")
                        expected = match.group(1)
                        control_args[-len(argspec)-1] = expected if argspec else expected
                        if control_rc != 1:
                            raise SystemExit(f"{relative}: control placeholder result receipt unexpected")
                        control_run = RUNS / f"{probe_key}-control-exec-confirm.log"
                        control_args[-(len(argspec) + 1)] = expected
                        if run(f"{probe_key}-control-exec-confirm", control_args, control_run) != 0:
                            raise SystemExit(f"{relative}: current #61 execution failed")
                        direct_run = RUNS / f"{probe_key}-direct-exec.log"
                        direct_args = [
                            "dotnet", str(RUNNER), "run", str(case_dir),
                            pe.name, type_name, method_name, expected, *argspec,
                        ]
                        if run(f"{probe_key}-direct-exec", direct_args, direct_run) != 0:
                            raise SystemExit(f"{relative}: direct execution differs for {method_name}")
                        exec_count += 1
                disposition = "direct-emitted"
            elif "EXPERIMENTAL_UNSUPPORTED" in direct_text:
                refusal = re.search(r"^EXPERIMENTAL_UNSUPPORTED kind=(\S+).*?message=(.+)$",
                                    direct_text, re.M)
                if refusal is None or "RESULT route=experimental-direct-pe" not in direct_text:
                    raise SystemExit(f"{relative}: unsupported result lacks a specific explicit limitation")
                if re.search(r"\b(BIR written|CIR written|ilemit invoked|fallback)\b", direct_text, re.I):
                    raise SystemExit(f"{relative}: selected unsupported case indicates a fallback/output path")
                disposition = "explicit-unsupported"
            else:
                raise SystemExit(f"{relative}: direct failed without explicit unsupported outcome")
        else:
            if not model_diags or model_diags != direct_diags:
                raise SystemExit(
                    f"{relative}: #61/direct diagnostic mismatch; "
                    f"control={model_diags!r} direct={direct_diags!r}"
                )
            if direct_rc == 0:
                raise SystemExit(f"{relative}: invalid source unexpectedly succeeded in direct route")
            disposition = "diagnostic-match"
        records.append({
            "case": relative, "class": group, "boundary": "single-file fixture",
            "model_exit": model_rc, "model_diagnostics": model_diags,
            "direct_exit": direct_rc, "direct_diagnostics": direct_diags,
            "disposition": disposition, "same_source": True, "same_compile_refs": True,
            "compile_refs_mode": "none (omitted from both model and direct argv)" if no_refs else "shared configured refs",
            "compile_refs_supplied": not no_refs,
            "source_sha256": sha256(source),
            "unsupported_reason": (
                refusal.group(0) if model_rc == 0 and direct_rc != 0 and "EXPERIMENTAL_UNSUPPORTED" in direct_text else None
            ),
            "control_pipeline": "adapter→bir2cir→ilemit" if model_rc == 0 else "diagnostic-only binding control",
            "execution_comparisons": exec_count,
            "direct_pe_sha256": sha256(pe) if model_rc == 0 and direct_rc == 0 else None,
            "control_pe_sha256": sha256(control_pe) if model_rc == 0 else None,
        })

# step07 remains a two-source group in both orders; do not flatten it.
step07 = FIXTURES / "step07"
for order, sources in [
    ("forward", [step07 / "main.kolt", step07 / "math.kolt"]),
    ("reverse", [step07 / "math.kolt", step07 / "main.kolt"]),
]:
    args = ["dotnet", str(CORE), *map(str, sources), "--compile-refs", REFS,
            "--experimental-direct-pe", str(ART / f"step07-{order}.dll")]
    log = RUNS / f"step07-{order}-direct.log"
    rc = run(f"step07-{order}-direct", args, log)
    text = log.read_text()
    if (rc == 0 or "EXPERIMENTAL_UNSUPPORTED kind=multi_file" not in text or
            "RESULT route=experimental-direct-pe" not in text):
        raise SystemExit(f"step07 {order}: expected explicit multi_file limitation, exit={rc}")
    records.append({
        "case": f"step07-{order}", "class": "multi-file step07", "boundary": "ordered group",
        "direct_exit": rc, "disposition": "explicit-unsupported: multi_file",
        "source_sha256": {p.relative_to(FIXTURES).as_posix(): sha256(p) for p in sources},
        "control": "S5-R02 stage1 current #61 forward/reverse controls",
    })

# Step07 negative cases remain grouped with the source declarations they import.
# Match #61's current binding diagnostics to the explicit experimental outcome.
step07_negative = step07 / "negative"
step07_cases = [
    ("unresolved-import",
     [step07_negative / "unresolved-import.kolt", step07 / "math.kolt"], REFS),
    ("ambiguous-import",
     [step07_negative / "ambiguous-import.kolt", step07_negative / "dup-a.kolt",
      step07_negative / "dup-b.kolt"], REFS),
    ("no-applicable-source",
     [step07_negative / "no-applicable-source.kolt", step07 / "math.kolt"], REFS),
    ("no-applicable-stdlib",
     [step07_negative / "no-applicable-stdlib.kolt", step07 / "math.kolt"], REFS),
    ("missing-import-call",
     [step07_negative / "missing-import-call.kolt", step07 / "math.kolt"], REFS),
]
no_private_refs = ";".join(
    line.strip() for line in REFS_FILE.read_text().splitlines()
    if line.strip() and not line.strip().endswith("/Kolt.Private.Stdlib.dll")
)
step07_cases.append((
    "stdlib-import-missing-binding",
    [step07_negative / "stdlib-import-missing-binding.kolt"],
    no_private_refs,
))
for name, sources, refs in step07_cases:
    control_args = ["dotnet", str(CORE), *map(str, sources), "--compile-refs", refs]
    direct_args = control_args + [
        "--experimental-direct-pe", str(ART / f"step07-{name}.dll")
    ]
    control_log = RUNS / f"step07-{name}-control.log"
    direct_log = RUNS / f"step07-{name}-direct.log"
    control_rc = run(f"step07-{name}-control", control_args, control_log)
    direct_rc = run(f"step07-{name}-direct", direct_args, direct_log)
    control_diags = DIAG.findall(control_log.read_text())
    direct_diags = DIAG.findall(direct_log.read_text())
    if control_rc == 0 or direct_rc == 0 or not control_diags or control_diags != direct_diags:
        raise SystemExit(f"step07 {name}: invalid/control diagnostic mismatch")
    records.append({
        "case": f"step07-negative-{name}", "class": "multi-file step07 negative",
        "boundary": "grouped source imports", "model_exit": control_rc,
        "model_diagnostics": control_diags, "direct_exit": direct_rc,
        "direct_diagnostics": direct_diags, "disposition": "diagnostic-match",
        "source_sha256": {p.relative_to(FIXTURES).as_posix(): sha256(p) for p in sources},
        "control": "same source group and references; S5-R02 also runs #61 pipeline refusal",
    })

# step08/09 producer inputs are separate source boundaries. The current #61
# producer/consumer receipt is S5-R02; this probe records explicit selected
# direct producer outcomes without replacing those grouped controls.
for step, producer in [
    ("step08", FIXTURES / "step08/library/math.kolt"),
    ("step08-bool", FIXTURES / "step08/library-bool/mathbool.kolt"),
    ("step09", FIXTURES / "step09/library/fib.kolt"),
]:
    args = ["dotnet", str(CORE), str(producer), "--compile-refs", REFS,
            "--experimental-direct-pe", str(ART / f"{step}-producer.dll")]
    log = RUNS / f"{step}-producer-direct.log"
    rc = run(f"{step}-producer-direct", args, log)
    text = log.read_text()
    if rc == 0:
        pe = ART / f"{step}-producer.dll"
        if not pe.is_file() or pe.read_bytes()[:2] != b"MZ":
            raise SystemExit(f"{step}: direct producer success without PE")
        provenance = re.search(
            r"^PROVENANCE producer=Kolt\.Semantic\.analyzeSources process=(\d+) compilationObject=(\d+)",
            text, re.M,
        )
        consumer = re.search(
            r"^DIRECT_CONSUMER process=(\d+) route=experimental-direct-pe compilationObject=(\d+)",
            text, re.M,
        )
        if provenance is None or consumer is None or provenance.groups() != consumer.groups():
            raise SystemExit(f"{step}: direct producer lacks same-process/live-compilation provenance")
        if not re.search(
            r"DIRECT_PE .*birConstructed=false cirConstructed=false serializedIr=false "
            r"bir2cirInvoked=false ilemitInvoked=false legacyExecutableInvoked=false",
            text,
        ):
            raise SystemExit(f"{step}: direct producer lacks no-fallback route observation")
        verify_log = RUNS / f"{step}-producer-ilverify.log"
        if run(f"{step}-producer-ilverify", ["tests/run-ilverify.sh", str(pe)], verify_log) != 0:
            raise SystemExit(f"{step}: direct producer ILVerify failed")
        inspect_log = RUNS / f"{step}-producer-inspect.log"
        if run(f"{step}-producer-inspect", ["dotnet", str(RUNNER), "inspect", str(pe)], inspect_log) != 0:
            raise SystemExit(f"{step}: direct producer metadata inspection failed")
        disposition = "direct-emitted-producer"
    elif "EXPERIMENTAL_UNSUPPORTED" in text:
        refusal = re.search(r"^EXPERIMENTAL_UNSUPPORTED kind=(\S+).*?message=(.+)$", text, re.M)
        if refusal is None or "RESULT route=experimental-direct-pe" not in text:
            raise SystemExit(f"{step}: producer refusal is not specific/explicit")
        disposition = "explicit-unsupported-producer"
    else:
        raise SystemExit(f"{step}: producer failure was not an explicit unsupported outcome")
    records.append({
        "case": f"{step}-producer", "class": "separate compilation",
        "boundary": "producer artifact", "direct_exit": rc,
        "source_files": [producer.relative_to(FIXTURES).as_posix()],
        "source_sha256": sha256(producer),
        "producer_pe_sha256": sha256(ART / f"{step}-producer.dll") if rc == 0 else None,
        "producer_validation": ({
            "ilverify_exit": 0, "metadata_inspection_exit": 0,
            "ilverify_log": str((RUNS / f"{step}-producer-ilverify.log").relative_to(OUT)),
            "metadata_log": str((RUNS / f"{step}-producer-inspect.log").relative_to(OUT)),
            "no_fallback_provenance": True,
        } if rc == 0 else None),
        "disposition": disposition,
        "unsupported_reason": refusal.group(0) if rc != 0 else None,
        "control": "fresh current #61 producer/consumer pipeline and S5-R02 integration control",
    })

# Consume each direct-produced producer through a separately compiled #61 consumer
# using an MSBuild-selected compile-reference set. Then explicitly exercise the
# opt-in consumer route, which must fail rather than fall back for source imports.
def selected_consumer_refs(key: str, producer: Path, producer2: Path | None = None) -> Path:
    output = ART / f"{key}-compile-refs.txt"
    props = [
        f"-p:TargetLibraryRef={ROOT / 'build/semantic-core/clr-fixture/ref/TargetLibrary.dll'}",
        f"-p:SemanticCompileRefsFile={output}",
        "-p:IncludeTargetLibrary=true",
        f"-p:SemanticProducerRef={producer}",
        f"-p:BaseIntermediateOutputPath={ART / (key + '-obj')}/",
        f"-p:BaseOutputPath={ART / (key + '-bin')}/",
    ]
    if producer2 is not None:
        props.append(f"-p:SemanticProducerRef2={producer2}")
    project = HERE / "clr-library/TargetContext.ktproj"
    restore_log = RUNS / f"{key}-refs-restore.log"
    if run(f"{key}-refs-restore", ["dotnet", "restore", str(project), *props, "-v", "q", "--nologo"],
           restore_log) != 0:
        raise SystemExit(f"{key}: MSBuild restore failed")
    refs_log = RUNS / f"{key}-refs-select.log"
    if run(f"{key}-refs-select", ["dotnet", "msbuild", str(project), "-nologo",
                                  "-t:DumpSemanticCompileRefs", *props], refs_log) != 0:
        raise SystemExit(f"{key}: MSBuild selected-reference target failed")
    selected = [line.strip() for line in output.read_text().splitlines() if line.strip()]
    if selected.count(str(producer)) != 1 or (producer2 and selected.count(str(producer2)) != 1):
        raise SystemExit(f"{key}: producer reference missing/duplicated in selected set")
    if str(ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll") in selected:
        raise SystemExit(f"{key}: runtime twin leaked into compile refs")
    return output


def compile_and_run_consumer(key: str, consumer: Path, selected_refs_file: Path,
                             producer: Path, run_case: tuple[str, str, str, list[str]] | None) -> None:
    selected_refs = ";".join(line.strip() for line in selected_refs_file.read_text().splitlines() if line.strip())
    consumer_art = ART / f"{key}-control"
    consumer_art.mkdir(parents=True, exist_ok=True)
    bir = consumer_art / "consumer.bir.json"
    control_args = ["dotnet", str(CORE), str(consumer), "--compile-refs", selected_refs,
                    "--emit-bir", str(bir)]
    adapter_log = RUNS / f"{key}-consumer-adapter.log"
    if run(f"{key}-consumer-adapter", control_args, adapter_log) != 0:
        raise SystemExit(f"{key}: current #61 consumer binding failed on direct producer metadata")
    direct_log = RUNS / f"{key}-consumer-direct.log"
    direct_args = ["dotnet", str(CORE), str(consumer), "--compile-refs", selected_refs,
                   "--experimental-direct-pe", str(consumer_art / "no-fallback.dll")]
    direct_rc = run(f"{key}-consumer-direct", direct_args, direct_log)
    direct_text = direct_log.read_text()
    direct_refusal = re.search(r"^EXPERIMENTAL_UNSUPPORTED kind=(\S+).*?message=(.+)$",
                               direct_text, re.M)
    if (direct_rc == 0 or direct_refusal is None or
            "RESULT route=experimental-direct-pe" not in direct_text):
        raise SystemExit(f"{key}: selected direct consumer did not explicitly reject unsupported imports")
    cir_dir = consumer_art / "cir"
    bir2cir_log = RUNS / f"{key}-consumer-bir2cir.log"
    if run(f"{key}-consumer-bir2cir", ["dotnet", str(BIR2CIR), str(cir_dir),
                                       "--compile-refs", selected_refs, str(bir)], bir2cir_log) != 0:
        raise SystemExit(f"{key}: current #61 consumer bir2cir failed")
    cir_files = sorted(str(path) for path in cir_dir.rglob("*.cir.json"))
    if not cir_files:
        raise SystemExit(f"{key}: current #61 consumer produced zero CIR files")
    app = consumer_art / "app"
    assembly = "S5Consumer"
    runtime_refs = ";".join([
        str(ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll"),
        str(ROOT / "build/clr-stdlib-rt/dll/Kolt.Stdlib.dll"), str(producer),
    ])
    ilemit_log = RUNS / f"{key}-consumer-ilemit.log"
    if run(f"{key}-consumer-ilemit", [
        "dotnet", str(ILEMIT), str(app), assembly, "--compile-refs", selected_refs,
        "--runtime-refs", runtime_refs, "--target-framework-moniker",
        ".NETCoreApp,Version=v10.0", *cir_files,
    ], ilemit_log) != 0:
        raise SystemExit(f"{key}: current #61 consumer ilemit failed")
    consumer_pe = app / f"{assembly}.dll"
    if not consumer_pe.is_file() or consumer_pe.read_bytes()[:2] != b"MZ":
        raise SystemExit(f"{key}: current #61 consumer did not emit PE")
    import shutil
    for dependency in (producer, ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll",
                       ROOT / "build/clr-stdlib-rt/dll/Kolt.Stdlib.dll"):
        if dependency.is_file():
            shutil.copy2(dependency, app / dependency.name)
    (app / f"{assembly}.runtimeconfig.json").write_text(
        '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}\n'
    )
    if run_case is not None:
        type_name, method_name, expected, argspec = run_case
        execute_log = RUNS / f"{key}-consumer-execution.log"
        if run(f"{key}-consumer-execution", [
            "dotnet", str(RUNNER), "run", str(app), consumer_pe.name,
            type_name, method_name, expected, *argspec,
        ], execute_log) != 0:
            raise SystemExit(f"{key}: #61 consumer execution against direct producer failed")
    else:
        execute_log = RUNS / f"{key}-consumer-execution.log"
        if run(f"{key}-consumer-execution", ["dotnet", str(consumer_pe)], execute_log) != 0:
            raise SystemExit(f"{key}: #61 consumer entry-point execution against direct producer failed")
    records.append({
        "case": f"{key}-consumer", "class": "separate compilation",
        "boundary": "direct producer PE → MSBuild-selected #61 consumer",
        "disposition": "current #61 consumer supported; experimental direct consumer explicitly unsupported",
        "source_files": [
            consumer.relative_to(FIXTURES).as_posix(),
            {
                "step08": "step08/library/math.kolt",
                "step08-bool": "step08/library-bool/mathbool.kolt",
                "step09": "step09/library/fib.kolt",
            }[key],
            *(
                ["step08/library/math.kolt"]
                if key == "step08-bool" else []
            ),
        ],
        "direct_consumer_exit": direct_rc, "direct_consumer_disposition": "explicit-unsupported: import lowering",
        "direct_consumer_limitation": direct_refusal.group(0),
        "control_consumer_exit": 0, "control_execution_exit": 0,
        "consumer_source_sha256": sha256(consumer),
        "producer_pe_sha256": sha256(producer),
        "selected_compile_refs_sha256": sha256(selected_refs_file),
        "consumer_pe_sha256": sha256(consumer_pe),
        "evidence": [str(adapter_log.relative_to(OUT)), str(bir2cir_log.relative_to(OUT)),
                     str(ilemit_log.relative_to(OUT)), str(execute_log.relative_to(OUT))],
    })


step08_producer = ART / "step08-producer.dll"
step08_bool_producer = ART / "step08-bool-producer.dll"
step09_producer = ART / "step09-producer.dll"
step08_refs = selected_consumer_refs("step08-consumer", step08_producer)
step08_bool_refs = selected_consumer_refs("step08-bool-consumer", step08_bool_producer, step08_producer)
step09_refs = selected_consumer_refs("step09-consumer", step09_producer)
compile_and_run_consumer(
    "step08", FIXTURES / "step08/app/main.kolt", step08_refs, step08_producer,
    ("app.MainKt", "combined", "327", ["int:10"]),
)
compile_and_run_consumer(
    "step08-bool", FIXTURES / "step08/app/bool-caller.kolt", step08_bool_refs,
    step08_bool_producer, ("app.BoolCallerKt", "pickByFlag", "1", ["bool:true"]),
)
compile_and_run_consumer(
    "step09", FIXTURES / "step09/app/main.kolt", step09_refs, step09_producer, None,
)
step09_negative = FIXTURES / "step09/negative/no-applicable.kolt"
negative_refs = ";".join([line.strip() for line in step09_refs.read_text().splitlines() if line.strip()])
control_log = RUNS / "step09-no-applicable-control.log"
direct_log = RUNS / "step09-no-applicable-direct.log"
negative_control_rc = run("step09-no-applicable-control", [
    "dotnet", str(CORE), str(step09_negative), "--compile-refs", negative_refs,
], control_log)
negative_direct_rc = run("step09-no-applicable-direct", [
    "dotnet", str(CORE), str(step09_negative), "--compile-refs", negative_refs,
    "--experimental-direct-pe", str(ART / "step09-no-applicable.dll"),
], direct_log)
negative_control_diags = DIAG.findall(control_log.read_text())
negative_direct_diags = DIAG.findall(direct_log.read_text())
if negative_control_rc == 0 or negative_direct_rc == 0 or not negative_control_diags or negative_control_diags != negative_direct_diags:
    raise SystemExit("step09 no-applicable: control/direct invalid diagnostic mismatch")
records.append({
    "case": "step09-no-applicable", "class": "separate compilation negative",
    "boundary": "negative consumer against separate producer metadata",
    "source_files": ["step09/negative/no-applicable.kolt"],
    "model_exit": negative_control_rc, "model_diagnostics": negative_control_diags,
    "direct_exit": negative_direct_rc, "direct_diagnostics": negative_direct_diags,
    "disposition": "diagnostic-match", "source_sha256": sha256(step09_negative),
    "selected_compile_refs_sha256": sha256(step09_refs),
})

# Reconcile the existing #61 reference-variant groups with paired model/direct
# observations. Each row retains the consumer boundary, producer inputs, exact
# reference set and configuration/order; the grouped tests are not flattened.
def build_current_producer(key: str, source: Path, assembly: str) -> Path:
    producer_root = ART / f"{key}-current-producer"
    bir = producer_root / "producer.bir.json"
    cir_dir = producer_root / "cir"
    app_dir = producer_root / "app"
    cir_dir.mkdir(parents=True, exist_ok=True)
    app_dir.mkdir(parents=True, exist_ok=True)
    adapter_log = RUNS / f"{key}-producer-adapter.log"
    if run(f"{key}-producer-adapter", [
        "dotnet", str(CORE), str(source), "--compile-refs", REFS,
        "--emit-bir", str(bir),
    ], adapter_log) != 0:
        raise SystemExit(f"{key}: current #61 producer adapter failed")
    bir2cir_log = RUNS / f"{key}-producer-bir2cir.log"
    if run(f"{key}-producer-bir2cir", [
        "dotnet", str(BIR2CIR), str(cir_dir), "--compile-refs", REFS, str(bir),
    ], bir2cir_log) != 0:
        raise SystemExit(f"{key}: current #61 producer bir2cir failed")
    cir_files = sorted(str(path) for path in cir_dir.rglob("*.cir.json"))
    if not cir_files:
        raise SystemExit(f"{key}: current #61 producer produced zero CIR files")
    ilemit_log = RUNS / f"{key}-producer-ilemit.log"
    runtime_refs = ";".join([
        str(ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll"),
        str(ROOT / "build/clr-stdlib-rt/dll/Kolt.Stdlib.dll"),
    ])
    if run(f"{key}-producer-ilemit", [
        "dotnet", str(ILEMIT), str(app_dir), assembly, "--compile-refs", REFS,
        "--runtime-refs", runtime_refs, "--target-framework-moniker",
        ".NETCoreApp,Version=v10.0", *cir_files,
    ], ilemit_log) != 0:
        raise SystemExit(f"{key}: current #61 producer ilemit failed")
    pe = app_dir / f"{assembly}.dll"
    if not pe.is_file() or pe.read_bytes()[:2] != b"MZ":
        raise SystemExit(f"{key}: current #61 producer PE missing")
    return pe


def make_variant_refs(key: str, refs: list[Path]) -> tuple[str, Path]:
    ref_file = ART / f"{key}-effective-compile-refs.txt"
    ref_file.write_text("".join(f"{path}\n" for path in refs))
    return ";".join(str(path) for path in refs), ref_file


def compare_reference_variant(
    key: str, source: Path, producer_sources: list[str], refs: list[Path],
    *, expected_control_success: bool = False, ref_order: str = "configured",
) -> None:
    ref_string, refs_file = make_variant_refs(key, refs)
    base = ["dotnet", str(CORE), str(source), "--compile-refs", ref_string]
    control_art = ART / f"{key}-current-control.bir.json"
    control_args = base + ["--emit-bir", str(control_art)]
    control_log = RUNS / f"{key}-current-control.log"
    control_rc = run(f"{key}-current-control", control_args, control_log)
    direct_pe = ART / f"{key}-direct.dll"
    direct_log = RUNS / f"{key}-direct.log"
    direct_rc = run(f"{key}-direct", base + [
        "--experimental-direct-pe", str(direct_pe),
    ], direct_log)
    control_text, direct_text = control_log.read_text(), direct_log.read_text()
    control_diags, direct_diags = DIAG.findall(control_text), DIAG.findall(direct_text)
    if expected_control_success:
        if control_rc != 0 or not control_art.is_file():
            raise SystemExit(f"{key}: current #61 reference-variant control failed")
        unsupported = re.search(
            r"^EXPERIMENTAL_UNSUPPORTED kind=(\S+).*?message=(.+)$", direct_text, re.M
        )
        if direct_rc == 0:
            if not direct_pe.is_file() or direct_pe.read_bytes()[:2] != b"MZ":
                raise SystemExit(f"{key}: direct success has no PE")
            provenance = re.search(
                r"^PROVENANCE producer=Kolt\.Semantic\.analyzeSources process=(\d+) compilationObject=(\d+)",
                direct_text, re.M,
            )
            consumer = re.search(
                r"^DIRECT_CONSUMER process=(\d+) route=experimental-direct-pe compilationObject=(\d+)",
                direct_text, re.M,
            )
            if provenance is None or consumer is None or provenance.groups() != consumer.groups():
                raise SystemExit(f"{key}: direct success lacks live-model provenance")
            if not re.search(
                r"DIRECT_PE .*birConstructed=false cirConstructed=false serializedIr=false "
                r"bir2cirInvoked=false ilemitInvoked=false legacyExecutableInvoked=false",
                direct_text,
            ):
                raise SystemExit(f"{key}: direct success lacks no-fallback observation")
            disposition = "direct-emitted"
        elif unsupported and "RESULT route=experimental-direct-pe" in direct_text:
            disposition = "current #61 supported; direct route explicitly unsupported"
        else:
            raise SystemExit(f"{key}: direct result neither valid PE nor specific refusal")
    else:
        if control_rc == 0 or direct_rc == 0 or not control_diags or control_diags != direct_diags:
            raise SystemExit(
                f"{key}: expected matched invalid-control/direct diagnostics; "
                f"control={control_diags!r} direct={direct_diags!r}"
            )
        disposition = "diagnostic-match"
    records.append({
        "case": key, "class": "step08/09 separate-compilation reference variant",
        "boundary": "grouped producer/consumer reference variant",
        "source_files": [source.relative_to(FIXTURES).as_posix(), *producer_sources],
        "reference_configuration": ref_order,
        "compile_refs_identical_for_model_and_direct": True,
        "compile_refs_file_sha256": sha256(refs_file),
        "compile_refs_count": len(refs),
        "model_exit": control_rc, "model_diagnostics": control_diags,
        "direct_exit": direct_rc, "direct_diagnostics": direct_diags,
        "disposition": disposition, "source_sha256": sha256(source),
        "unsupported_reason": (
            unsupported.group(0) if expected_control_success and direct_rc != 0 and unsupported else None
        ),
        "added_reference_sha256": [
            {"path": str(path), "sha256": sha256(path)}
            for path in refs if path not in base_refs and path.is_file()
        ],
        "effective_compile_refs_file": str(refs_file.relative_to(OUT)),
        "evidence": [str(control_log.relative_to(OUT)), str(direct_log.relative_to(OUT))],
    })


step08_library = FIXTURES / "step08/library/math.kolt"
step08_bool_library = FIXTURES / "step08/library-bool/mathbool.kolt"
step08_main = FIXTURES / "step08/app/main.kolt"
step08_bool_caller = FIXTURES / "step08/app/bool-caller.kolt"
step09_library = FIXTURES / "step09/library/fib.kolt"
step09_main = FIXTURES / "step09/app/main.kolt"
step08_current = build_current_producer("variant-step08", step08_library, "S5VariantMath")
step08_conflict_source = ART / "variant-step08-conflict-src/math.kolt"
step08_conflict_source.parent.mkdir(parents=True, exist_ok=True)
step08_conflict_source.write_bytes(step08_library.read_bytes())
step08_conflict = build_current_producer(
    "variant-step08-conflict", step08_conflict_source, "S5VariantMathConflict"
)
step09_current = build_current_producer("variant-step09", step09_library, "S5VariantFib")
step09_conflict_source = ART / "variant-step09-conflict-src/fib.kolt"
step09_conflict_source.parent.mkdir(parents=True, exist_ok=True)
step09_conflict_source.write_bytes(step09_library.read_bytes())
step09_conflict = build_current_producer(
    "variant-step09-conflict", step09_conflict_source, "S5VariantFibConflict"
)
carrierless = ROOT / "build/semantic-core/clr-fixture/carrierless/CarrierlessMath.dll"
if not carrierless.is_file():
    raise SystemExit("step08 carrierless reference fixture missing")
base_refs = [Path(item) for item in REFS.split(";") if item]
step08_prod_sources = ["step08/library/math.kolt"]
step09_prod_sources = ["step09/library/fib.kolt"]
compare_reference_variant(
    "step08-missing-producer", step08_main, step08_prod_sources, base_refs,
    ref_order="MSBuild-selected base refs without the runtime-twin producer",
)
compare_reference_variant(
    "step08-wrong-signature", step08_bool_caller, step08_prod_sources,
    [*base_refs, step08_current],
    ref_order="MSBuild-selected base refs plus Int producer; Boolean call is non-applicable",
)
compare_reference_variant(
    "step08-carrierless", step08_main, step08_prod_sources, [*base_refs, carrierless],
    ref_order="MSBuild-selected base refs plus carrierless producer",
)
compare_reference_variant(
    "step08-conflicting-producers", step08_main,
    ["step08/library/math.kolt", "step08/library/math.kolt"],
    [*base_refs, step08_current, step08_conflict],
    ref_order="MSBuild-selected base refs plus two conflicting producer assemblies",
)
compare_reference_variant(
    "step09-missing-producer", step09_main, step09_prod_sources, base_refs,
    ref_order="MSBuild-selected base refs without the runtime-twin producer",
)
compare_reference_variant(
    "step09-reference-order-producer-last", step09_main, step09_prod_sources,
    [*base_refs, step09_current], expected_control_success=True,
    ref_order="base refs followed by producer (R52 standard order)",
)
compare_reference_variant(
    "step09-reference-order-producer-first", step09_main, step09_prod_sources,
    [step09_current, *base_refs], expected_control_success=True,
    ref_order="producer followed by base refs (R52 reversed order)",
)
compare_reference_variant(
    "step09-conflicting-producers", step09_main,
    ["step09/library/fib.kolt", "step09/library/fib.kolt"],
    [*base_refs, step09_current, step09_conflict],
    ref_order="MSBuild-selected base refs plus two conflicting producer assemblies",
)
compare_reference_variant(
    "step09-conflicting-producers-reversed", step09_main,
    ["step09/library/fib.kolt", "step09/library/fib.kolt"],
    [*base_refs, step09_conflict, step09_current],
    ref_order="MSBuild-selected base refs plus conflicting producers in reverse order",
)

# CHECK round2 discriminating #61 controls: reproduce the missing-private-stdlib
# and malformed producer-reference inputs on both routes, retaining the entire
# ordered diagnostic tuple (id, severity, span, location, message). Divergence is
# recorded as such and is never replaced by an explicit-unsupported success.
def compare_discriminating_reference_case(
    key: str, source: Path, refs: list[str], refs_file: Path, expected_diags: list[tuple[str, str, str, str, str]],
    reference_configuration: str, extra_reference: Path | None = None,
) -> None:
    ref_string = ";".join(refs)
    control_bir = ART / f"{key}-control.bir.json"
    control_argv = [
        "dotnet", str(CORE), str(source), "--compile-refs", ref_string,
        "--emit-bir", str(control_bir),
    ]
    control_log = RUNS / f"{key}-current-control.log"
    control_rc = run(f"{key}-current-control", control_argv, control_log)
    direct_pe = ART / f"{key}-direct.dll"
    direct_argv = [
        "dotnet", str(CORE), str(source), "--compile-refs", ref_string,
        "--experimental-direct-pe", str(direct_pe),
    ]
    direct_log = RUNS / f"{key}-direct.log"
    direct_rc = run(f"{key}-direct", direct_argv, direct_log)
    control_text, direct_text = control_log.read_text(), direct_log.read_text()
    control_sequence = [list(row) for row in DIAG_FULL.findall(control_text)]
    direct_sequence = [list(row) for row in DIAG_FULL.findall(direct_text)]
    expected_sequence = [list(row) for row in expected_diags]
    control_matches = control_rc == 1 and control_sequence == expected_sequence
    direct_matches = direct_rc == 1 and direct_sequence == expected_sequence
    if control_matches and direct_matches:
        disposition = "diagnostic-match"
    elif "EXPERIMENTAL_UNSUPPORTED" in direct_text:
        disposition = "direct-route-unsupported-divergence"
    elif direct_rc == 0:
        disposition = "direct-success-divergence"
    elif not direct_matches:
        disposition = "direct-diagnostic-divergence"
    else:
        disposition = "current-control-divergence"
    malformed_before = sha256(extra_reference) if extra_reference is not None else None
    records.append({
        "case": key,
        "class": "S5 r2 discriminating reference configuration",
        "boundary": "paired current #61 control and experimental direct route",
        "source_files": [source.relative_to(FIXTURES).as_posix()],
        "source_sha256": sha256(source),
        "reference_configuration": reference_configuration,
        "compile_refs_identical_for_model_and_direct": True,
        "compile_refs_count": len(refs),
        "compile_refs_file": str(refs_file.relative_to(ROOT)),
        "compile_refs_file_sha256": sha256(refs_file),
        "compile_refs_argument_sha256": hashlib.sha256(ref_string.encode()).hexdigest(),
        "compile_refs_argument": ref_string,
        "additional_reference_path": str(extra_reference) if extra_reference else None,
        "additional_reference_sha256": malformed_before,
        "expected_diagnostics": expected_sequence,
        "model_exit": control_rc,
        "model_diagnostics": control_sequence,
        "model_matches_expected": control_matches,
        "direct_exit": direct_rc,
        "direct_diagnostics": direct_sequence,
        "direct_matches_expected": direct_matches,
        "diagnostic_sequences_equal": control_sequence == direct_sequence,
        "disposition": disposition,
        "unsupported_text": (
            re.search(r"^EXPERIMENTAL_UNSUPPORTED .*?$", direct_text, re.M).group(0)
            if "EXPERIMENTAL_UNSUPPORTED" in direct_text else None
        ),
        "evidence": [str(control_log.relative_to(OUT)), str(direct_log.relative_to(OUT))],
    })
    if extra_reference is not None and sha256(extra_reference) != malformed_before:
        raise SystemExit(f"{key}: existing malformed carrier was modified")


sum_squares_source = FIXTURES / "positive/sum-squares.kolt"
no_private_refs_file = ART / "r2-sumsquares-no-private-compile-refs.txt"
no_private_refs = [
    line.strip() for line in REFS_FILE.read_text().splitlines()
    if line.strip() and not line.strip().endswith("/Kolt.Private.Stdlib.dll")
]
no_private_refs_file.write_text("".join(f"{line}\n" for line in no_private_refs))
if len(no_private_refs) != 169 or any(
    line.endswith("/Kolt.Private.Stdlib.dll") for line in no_private_refs
):
    raise SystemExit("R52 no-private-stdlib effective references are not the expected 169-entry set")
if not any(line.endswith("/Kolt.Stdlib.dll") for line in no_private_refs):
    raise SystemExit("R52 no-private-stdlib set unexpectedly lacks runtime Kolt.Stdlib")
sum_squares_expected = [
    (
        "KSE0019", "error", "47:11", f"{sum_squares_source}:2:18",
        "kotlin.IntArray declaration resolution failed for IntArray constructor: "
        "kotlin.IntArray declaration was not found in Kolt.Private.Stdlib within target compile references",
    ),
    (
        "KSE0001", "error", "106:6", f"{sum_squares_source}:5:16",
        "unresolved reference 'values'",
    ),
]
compare_discriminating_reference_case(
    "s5-r2-stdlib-absent-sumsquares", sum_squares_source, no_private_refs,
    no_private_refs_file, sum_squares_expected,
    "170 selected base refs minus Kolt.Private.Stdlib; runtime Kolt.Stdlib retained",
)

malformed_source = FIXTURES / "step08/app/main.kolt"
malformed_refs_file = ROOT / "build/semantic-core/clr-fixture/compile-refs-malformed.txt"
malformed_refs = [
    line.strip() for line in malformed_refs_file.read_text().splitlines() if line.strip()
]
malformed_carrier = ROOT / "build/semantic-core/clr-fixture/malformed/KoltMathMalformed.dll"
if len(malformed_refs) != 171 or sha256(malformed_refs_file) != \
        "107275355501d20310fa5f27adfa683be16d84fd676c02fdaed29a95f60a0543":
    raise SystemExit("existing malformed-carrier reference set differs from R52")
if str(malformed_carrier) not in malformed_refs or not malformed_carrier.is_file():
    raise SystemExit("existing malformed carrier is absent from the selected 171-reference set")
malformed_expected = [
    (
        "KSE0024", "error", "42:24", f"{malformed_source}:4:1",
        "Kolt library import 'math.sumSquares' failed: Kolt library function "
        "'math.sumSquares' declaration identity carrier is malformed in KoltMathMalformed: "
        "unsupported declaration identity format 'bogus-format'",
    ),
    (
        "KSE0008", "error", "97:14", f"{malformed_source}:7:13",
        "no applicable public static CLR member for call 'sumSquares' in target compile references",
    ),
    (
        "KSE0008", "error", "155:13", f"{malformed_source}:11:12",
        "no applicable public static CLR member for call 'sumSquares' in target compile references",
    ),
]
compare_discriminating_reference_case(
    "s5-r2-malformed-carrier", malformed_source, malformed_refs,
    malformed_refs_file, malformed_expected,
    "R52 unchanged compile-refs-malformed.txt; 171 references; exact logged digest",
    malformed_carrier,
)

manifest = {
    "candidate_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
    "candidate_branch": subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip(),
    "candidate_product_sources": {
        str(path.relative_to(ROOT)): sha256(path) for path in [
            ROOT / "src/compiler/semantic-core/src/Kolt/Semantic/Main.kt",
            ROOT / "src/compiler/semantic-core/src/Kolt/Experimental/ExperimentalIntake.kt",
            ROOT / "src/compiler/semantic-core/src/Kolt/Experimental/DirectLowering.kt",
            ROOT / "src/compiler/semantic-core/src/Kolt/Experimental/DirectPeEmitter.kt",
            HERE / "run-s2-intake.sh", HERE / "verify_s2_intake.py",
            HERE / "run-s3-direct.sh", HERE / "verify_s3_direct.py",
            HERE / "run-s4-direct.sh", HERE / "run-s5-differential.py",
        ]
    },
    "compiled_core_sha256": sha256(CORE),
    "bir2cir_sha256": sha256(BIR2CIR),
    "ilemit_sha256": sha256(ILEMIT),
    "compile_refs_sha256": sha256(REFS_FILE),
    "runtime_target_ref_sha256": sha256(ROOT / "build/semantic-core/clr-fixture/ref/TargetLibrary.dll"),
    "runtime_target_library_sha256": sha256(ROOT / "build/semantic-core/clr-fixture/runtime/TargetLibrary.dll"),
    "runtime_stdlib_sha256": sha256(ROOT / "build/clr-stdlib-rt/dll/Kolt.Stdlib.dll"),
    "jdk_java": os.environ.get("JAVA_HOME", "unset"),
    "dotnet_sdk_version": subprocess.check_output(["dotnet", "--version"], cwd=ROOT, text=True).strip(),
    "fixture_count": sum(1 for g in GROUPS for _ in (FIXTURES / g).glob("*.kolt")),
    "single_fixture_cases": [r for r in records if "case" in r and r["boundary"] == "single-file fixture"],
    "group_cases": [r for r in records if "case" in r and r["boundary"] != "single-file fixture"],
    "runs": [r for r in records if "id" in r],
}
run_paths = [str(row["log"]) for row in manifest["runs"]]
if len(run_paths) != len(set(run_paths)):
    raise SystemExit("matrix subprocess log-path collision")
for row in manifest["runs"]:
    log_path = OUT / str(row["log"])
    if not log_path.is_file() or sha256(log_path) != row["log_sha256"]:
        raise SystemExit(f"matrix subprocess log missing or changed: {row['log']}")
covered_sources = set()
for case in manifest["single_fixture_cases"] + manifest["group_cases"]:
    if case.get("boundary") == "single-file fixture":
        covered_sources.add(str(case["case"]))
    covered_sources.update(case.get("source_files", []))
    source_digests = case.get("source_sha256")
    if isinstance(source_digests, dict):
        covered_sources.update(source_digests.keys())
manifest["fixture_source_coverage"] = {
    "expected": 78, "unique_sources_observed": len(covered_sources),
    "missing": sorted(
        path.relative_to(FIXTURES).as_posix()
        for path in FIXTURES.rglob("*.kolt")
        if path.relative_to(FIXTURES).as_posix() not in covered_sources
    ),
    "unexpected": sorted(
        source for source in covered_sources
        if not (FIXTURES / source).is_file()
    ),
}
if manifest["fixture_source_coverage"]["unique_sources_observed"] != 78 or \
        manifest["fixture_source_coverage"]["missing"] or manifest["fixture_source_coverage"]["unexpected"]:
    raise SystemExit("matrix source-file coverage does not account for all 78 fixtures")
manifest_path = ATTEMPT_ROOT / "artifacts/S5-matrix-manifest.json"
manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
counts: dict[str, int] = {}
for case in manifest["single_fixture_cases"] + manifest["group_cases"]:
    counts[str(case["disposition"])] = counts.get(str(case["disposition"]), 0) + 1
print(f"S5_MATRIX_OK fixtures={manifest['fixture_count']} single_cases={len(manifest['single_fixture_cases'])} "
      f"group_cases={len(manifest['group_cases'])} dispositions={json.dumps(counts, sort_keys=True)}")
