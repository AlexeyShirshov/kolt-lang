#!/usr/bin/env python3
"""Check that relocated documentation paths are not used by active tracked files."""

import pathlib
import subprocess
import sys

MOVED = {
    "README.dotkt.md": "docs/specs/legacy/dotkt-readme.md",
    "docs/agent-workflow.md": "docs/project/internal/agent-workflow.md",
    "docs/application-manifest.md": "docs/reference/application-manifest.md",
    "docs/architecture.md": "docs/specs/compiler/architecture.md",
    "docs/bir-cir-spec.md": "docs/specs/compiler/ir/bir-cir-spec.md",
    "docs/bir-cir.schema.json": "docs/specs/compiler/ir/bir-cir.schema.json",
    "docs/kotlin-typealias.schema.json": "docs/specs/compiler/ir/kotlin-typealias.schema.json",
    "docs/bir2cir-phase-contracts.md": "docs/specs/compiler/lowering/phase-contracts.md",
    "docs/bir2cir-state-ownership.md": "docs/specs/compiler/lowering/state-ownership.md",
    "docs/design-compiler-modes.md": "docs/specs/compiler/build/compilation.md",
    "docs/design-stdlib-compilation.md": "docs/specs/compiler/build/compilation.md",
    "docs/design-target-reference-emission.md": "docs/specs/compiler/build/target-references.md",
    "docs/design-primitive-dual-representation.md": "docs/specs/compiler/representation/values.md",
    "docs/design-charsequence-clr-string.md": "docs/specs/compiler/representation/values.md",
    "docs/design-function-value-representation.md": "docs/specs/compiler/representation/values.md",
    "docs/design-clr-collection-binding.md": "docs/specs/compiler/representation/collections.md",
    "docs/design-clr-property-model.md": "docs/specs/compiler/interop/properties.md",
    "docs/design-clr-event-model.md": "docs/specs/compiler/interop/events.md",
    "docs/design-projected-generic-constraints.md": "docs/specs/compiler/metadata/generic-constraints.md",
    "docs/design-kotlin-metadata-attributes.md": "docs/specs/compiler/metadata/source-carriers.md",
    "docs/design-nunit-test-harness.md": "docs/specs/compiler/testing.md",
    "docs/design-dll2klib.md": "docs/specs/legacy/dll2klib.md",
    "docs/kotlin-frontend-bump-playbook.md": "docs/specs/legacy/frontend-upgrade.md",
    "docs/design-ktproj-mpp.md": "docs/specs/legacy/multiplatform-sdk.md",
    "docs/kolt-semantics.md": "docs/specs/legacy/kotlin-clr-semantics.md",
    "docs/coroutine-abi.md": "docs/specs/legacy/coroutines.md",
    "docs/design-coroutine-cold-core-task-bridge.md": "docs/specs/legacy/coroutines.md"
}

ROOT = pathlib.Path(__file__).resolve().parents[1]
ALLOWED = {"README.md", "index.md", "toc.yml", "docfx.json"}

def main():
    errors = []
    for path in sorted((ROOT / "docs").iterdir()):
        if path.is_file() and path.name not in ALLOWED:
            errors.append(f"Unexpected loose docs file: {path.relative_to(ROOT)}")
    # Historical changelog and original upstream README are not active contracts.
    # Search fixed repository-relative names, including generated headers and scripts.
    command = ["git", "grep", "-n", "-F"]
    for old in MOVED:
        command.extend(["-e", old])
    command.extend(["--", ".", ":(exclude)scripts/check-doc-layout.py",
                    ":(exclude)CHANGELOG.md", ":(exclude)docs/specs/legacy/dotkt-readme.md"])
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    if result.returncode == 0:
        errors.append("References to relocated documentation:\n" + result.stdout)
    elif result.returncode != 1:
        errors.append(result.stderr or f"git grep failed: {result.returncode}")
    for old, new in MOVED.items():
        if (ROOT / old).exists():
            errors.append(f"Old path still exists: {old}")
        if not (ROOT / new).is_file():
            errors.append(f"Missing relocated document: {new}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Documentation layout: {len(MOVED)} former paths checked")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
