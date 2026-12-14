#!/usr/bin/env bash
# Formal IL verification for the categorized NUnit suites — run ONCE over each Kolt-emitted test
# assembly (not per-case). ilverify checks only the target assembly's own methods; the -r sets are resolution
# scopes only (the shared framework + the assembly's own output dir, which already holds NUnit/stdlib/producer).
# Whole-assembly verification replaces the former per-case, per-dll shell invocations.
#
# Green (exit 0) requires a completed verifier run, and every finding must match a narrow baseline below:
#
#   * ILVERIFY_XFAIL — a real, runtime-safe compiler defect awaiting a fix.
#   * ILVERIFY_UNVERIFIABLE — intentionally unverifiable ECMA-335 IL whose runtime behavior is separately tested.
#   * ILVERIFY_SPAN_RETURN — exact Span-return fixtures hitting ILVerify's known provenance limitation.
#
# UNVERIFIABLE entries match only ILVerify's `[Unverifiable]` finding kind; a different error on the same method is
# a NEW-FAIL. A focused unsafe-signature test may additionally pass
# `--allow-unmanaged-pointer=<method-key>`: that invocation-local key matches only `[UnmanagedPointer]`, so an unsafe
# pointer fixture cannot weaken the permanent whole-suite baseline. Both paths keep the same narrow method identity.
#
# --audit-baseline additionally reddens on a DEAD key: a baseline entry that matched no finding at all has
# rotted into a mask for whatever finding lands on that method next. It is reported as
# `FIXED … remove it from the xfail list`, and stays red until the entry is pruned.
# Opt-in because the audit is only meaningful over the COMPLETE emitted set: tests/packaged-sdk/run.sh verifies
# a two-assembly subset, where an unmatched key means "not in this subset", not "fixed".
# tests/run-nunit-tests.sh, which verifies every emitted suite assembly, passes it.
#
# Usage: tests/run-ilverify.sh [--audit-baseline] <emitted-test-assembly.dll> [<more.dll> ...]
set -euo pipefail

# Repo root: the runtime-stdlib allowance below anchors to the exact canonical input assembly
# path ($ROOT/build/clr-stdlib-rt/dll/Kolt.Stdlib.dll), not to a filename substring.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CANONICAL_RT="$ROOT/build/clr-stdlib-rt/dll/Kolt.Stdlib.dll"

# Known runtime-safe compiler defects (substring -> reason). Keys are narrow fixture/method or
# emitted-type identifiers so they only mask the documented shape.
declare -A ILVERIFY_XFAIL=(
)

# Intentionally unverifiable ECMA-335 IL. These are not failed tests and not compiler defects:
# `localloc` produces a transient unmanaged pointer, so ILVerify correctly classifies its use as unverifiable. The
# runtime fixtures validate the resulting stack-buffer writes, reads, bounds behavior, Span interop and byref aliasing.
# Two forms are allowed:
#   * ILVERIFY_UNVERIFIABLE — legacy method-level entries (substring -> reason) that retain their documented
#     multi-occurrence method semantics; the classifier requires `Error [Unverifiable]` and the method key in the
#     method-identity field. The verifier message suffix is not part of this identity.
#   * ILVERIFY_UNVERIFIABLE_EXACT — occurrence-specific entries matched by WHOLE-LINE EQUALITY (both path
#     boundaries and the exact suffix bound by the key) and at most once per input set; a recognized line that
#     merely contains the key inside another field, a prefixed path, another method/offset/kind, or a duplicate
#     is a NEW-FAIL.
declare -A ILVERIFY_UNVERIFIABLE=(
	["StackBufferTests::stackAllocationAndSpanInterop()"]="by design: stackalloc emits localloc and transient unmanaged-pointer operations; runtime assertions validate the resulting buffer and Span behavior"
	["ByRefParameterTests::byrefOfAStackSlotEvaluatesItsIndexOnce()"]="by design: taking a stack-buffer slot by reference uses the same localloc-backed unmanaged pointer; runtime assertions validate aliasing and single evaluation"
)
# Exact occurrence-specific unverifiable entries (whole-line key -> reason). Whole-line equality binds
# both path boundaries and the exact suffix; a recognized line containing the key inside another field,
# a prefixed path, a foreign path/name, another offset/method/kind, or a duplicate is a NEW-FAIL.
declare -A ILVERIFY_UNVERIFIABLE_EXACT=(
	# rt stdlib StringBuilder.append(Int/Long) invariant-digit scratch: each stackBuffer<Char>(20)
	# body (StringBuilderClr.kt:102/:123) emits exactly two [Unverifiable] instructions -- localloc
	# and the initblk consuming it. Each key is the exact full diagnostic line: the
	# `[IL]: Error [Unverifiable]: [` prefix, the exact canonical input path, method/signature, IL
	# offset and the exact `] Instruction cannot be verified.` suffix; matched at most once. A
	# prefixed path (e.g. /probe-prefix + canonical path), foreign path/name, different identity,
	# another offset/method/kind, or a duplicate occurrence (including duplicate input path) is a NEW-FAIL.
	["[IL]: Error [Unverifiable]: [$ROOT/build/clr-stdlib-rt/dll/Kolt.Stdlib.dll : kolt\$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int32)][offset 0x00000037] Instruction cannot be verified."]="by design: StringBuilder.append(Int) stackBuffer<Char>(20) localloc (transient unmanaged pointer) at this exact offset; runtime fixtures validate the digit scratch"
	["[IL]: Error [Unverifiable]: [$ROOT/build/clr-stdlib-rt/dll/Kolt.Stdlib.dll : kolt\$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int32)][offset 0x0000003C] Instruction cannot be verified."]="by design: StringBuilder.append(Int) stackBuffer<Char>(20) initblk consuming the localloc result at this exact offset; same runtime-validated digit scratch"
	["[IL]: Error [Unverifiable]: [$ROOT/build/clr-stdlib-rt/dll/Kolt.Stdlib.dll : kolt\$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int64)][offset 0x00000036] Instruction cannot be verified."]="by design: StringBuilder.append(Long) stackBuffer<Char>(20) localloc (transient unmanaged pointer) at this exact offset; runtime fixtures validate the digit scratch"
	["[IL]: Error [Unverifiable]: [$ROOT/build/clr-stdlib-rt/dll/Kolt.Stdlib.dll : kolt\$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int64)][offset 0x0000003B] Instruction cannot be verified."]="by design: StringBuilder.append(Long) stackBuffer<Char>(20) initblk consuming the localloc result at this exact offset; same runtime-validated digit scratch"
)
declare -A ALLOWED_UNMANAGED_POINTER=()

# These methods return their input Span or a view of a heap array. Equivalent C# methods
# produce ReturnPtrToStack too. Their NUnit runtime checks remain mandatory; this is not a compiler
# defect or permission to ignore other errors involving Span. Assembly, full method and error kind
# must all match. Generated-name drift is deliberately caught by --audit-baseline.
declare -A ILVERIFY_SPAN_RETURN=(
	['NominalFunctionDelegateTests::heapView(int32[])']='forwarded heap-array Span'
	['NominalFunctionDelegateTests::kolt:lambda:62([S.P.CoreLib]System.Span`1<int32>)']='input Span identity callback'
	['NominalFunctionDelegateTests+kolt$NominalFunctionDelegateTestsKt$Closure183::invoke()']='heap-array Span callback'
)

ILV="$(find "$HOME/.dotnet" -name 'ILVerify.dll' 2>/dev/null | head -1)"
[[ -n "$ILV" ]] || { echo "ilverify: ILVerify.dll not found — install: dotnet tool install -g dotnet-ilverify --version 10.0.15"; exit 1; }
# Shared-framework resolution: DOTNET_ROOT, then /usr/share/dotnet, then ~/.dotnet.
# First root whose shared/Microsoft.NETCore.App exists wins (standard-root precedence
# is preserved when DOTNET_ROOT is unset); version-sort-last within the chosen root.
RTDIR=""
for _root in ${DOTNET_ROOT:+"$DOTNET_ROOT"} /usr/share/dotnet "$HOME/.dotnet"; do
	if [[ -d "$_root/shared/Microsoft.NETCore.App" ]]; then
		RTDIR="$(ls -d "$_root"/shared/Microsoft.NETCore.App/* 2>/dev/null | sort -V | tail -1)"
		[[ -n "$RTDIR" ]] && break
	fi
done
# End shared-framework resolution.
[[ -d "$RTDIR" ]] || { echo "ilverify: Microsoft.NETCore.App shared framework not found"; exit 1; }

audit=0
declare -a DLLS=()
for arg in "$@"; do
	case "$arg" in
		--audit-baseline) audit=1 ;;
		--allow-unmanaged-pointer=*)
			key="${arg#*=}"
			[[ -n "$key" ]] || { echo "run-ilverify: empty unmanaged-pointer method key" >&2; exit 2; }
			ALLOWED_UNMANAGED_POINTER["$key"]=1
			;;
		-*) echo "run-ilverify: unknown option '$arg'" >&2; exit 2 ;;
		*) DLLS+=("$arg") ;;
	esac
done
(( ${#DLLS[@]} )) || { echo "run-ilverify: no assembly given" >&2; exit 2; }

# Which baseline keys actually masked a finding, accumulated across every verified assembly (a key is expected
# to match in exactly one of them). Read by the --audit-baseline dead-key verdict below.
declare -A MATCHED_XFAIL=()
declare -A MATCHED_UNVERIFIABLE=()
declare -A UNVERIFIABLE_MATCH_COUNT=()
declare -A MATCHED_UNMANAGED_POINTER=()
declare -A MATCHED_SPAN_RETURN=()

FINDING_CLASS=""
legacy_method_segment() { # <line> -> 0 and LEGACY_METHOD_SEGMENT when the diagnostic field is closed and has a method segment
	local line="$1" rest field="" ch depth=0 i found=0
	LEGACY_METHOD_SEGMENT=""
	[[ "$line" == *"[Unverifiable]: ["* ]] || return 1
	rest="${line#*\[Unverifiable\]: \[}"
	for ((i=0; i<${#rest}; i++)); do
		ch="${rest:i:1}"
		if [[ "$ch" == "[" ]]; then
			depth=$((depth+1))
		elif [[ "$ch" == "]" ]]; then
			if (( depth == 0 )); then
				found=1
				break
			fi
			depth=$((depth-1))
		fi
		field+="$ch"
	done
	(( found )) || return 1
	[[ "$field" == *" : "* ]] || return 1
	LEGACY_METHOD_SEGMENT="${field#* : }"
	return 0
}
classify_finding() { # <finding line> -> 0 if classified, setting FINDING_CLASS and recording its key
	local line="$1" key
	FINDING_CLASS=""
	# Metadata errors are never covered by method-level IL allowances.
	[[ "$line" == '[IL]: Error ['* ]] || return 1
	if [[ "$dll" == */InteropConsumer.Tests.dll && "$line" == '[IL]: Error [ReturnPtrToStack]:'* ]]; then
		for key in "${!ILVERIFY_SPAN_RETURN[@]}"; do
			[[ "$line" == *"[$dll : $key][offset "* ]] || continue
			MATCHED_SPAN_RETURN["$key"]=1
			FINDING_CLASS="SPAN_RETURN"
			return 0
		done
	fi
	if [[ "$line" == *"Error [UnmanagedPointer]"* ]]; then
		for key in "${!ALLOWED_UNMANAGED_POINTER[@]}"; do
			[[ "$line" == *"$key"* ]] || continue
			MATCHED_UNMANAGED_POINTER["$key"]=1
			FINDING_CLASS="UNMANAGED_POINTER"
			return 0
		done
	fi
	if [[ "$line" == *"Error [Unverifiable]"* ]]; then
		# Exact occurrence-specific entries: whole-line equality, at most once per input set.
		for key in "${!ILVERIFY_UNVERIFIABLE_EXACT[@]}"; do
			[[ "$line" == "$key" ]] || continue
			if (( ${UNVERIFIABLE_MATCH_COUNT["$key"]:-0} > 0 )); then
				return 1
			fi
			MATCHED_UNVERIFIABLE["$key"]=1
			UNVERIFIABLE_MATCH_COUNT["$key"]=1
			FINDING_CLASS="UNVERIFIABLE"
			return 0
		done
		# Legacy method-level entries: compare within the actual diagnostic field/method segment
		# (not the whole line), so a field-shaped message cannot borrow the allowance.
		if legacy_method_segment "$line"; then
			for key in "${!ILVERIFY_UNVERIFIABLE[@]}"; do
				[[ "$LEGACY_METHOD_SEGMENT" == "$key"* ]] || continue
				MATCHED_UNVERIFIABLE["$key"]=1
				FINDING_CLASS="UNVERIFIABLE"
				return 0
			done
		fi
	fi
	for key in "${!ILVERIFY_XFAIL[@]}"; do
		[[ "$line" == *"$key"* ]] || continue
		MATCHED_XFAIL["$key"]=1
		FINDING_CLASS="XFAIL"
		return 0
	done
	return 1
}

rc=0
verification_incomplete=0
canonical_rt_verified=0
for dll in "${DLLS[@]}"; do
	[[ -f "$dll" ]] || { echo "ilverify: MISSING $dll"; rc=1; verification_incomplete=1; continue; }
	bindir="$(dirname "$dll")"
	# Use an absolute input so the completion footer identifies precisely this assembly.
	dll="$(cd "$bindir" && pwd)/$(basename "$dll")"
	[[ "$dll" == "$CANONICAL_RT" ]] && canonical_rt_verified=1
	verifier_status=0
	out="$(dotnet "$ILV" "$dll" -r "$RTDIR/*.dll" -r "$bindir/*.dll" 2>&1)" || verifier_status=$?
	mapfile -t findings < <(grep -E '^(\[(IL|MD)\]: Error|Error \[)' <<<"$out" || true)
	# ILVerify returns 2 for a completed run with findings, 0 for a clean run. Exceptions and
	# invocation failures must not become baseline allowances, even after some findings were printed.
	# The footer is emitted only after both method and type verification. Matching its count also
	# prevents an unrecognized diagnostic format from silently disappearing from classification.
	completed=0
	if (( verifier_status == 0 && ${#findings[@]} == 0 )); then
		if grep -Fxq "All Classes and Methods in $dll Verified." <<<"$out"; then completed=1; fi
	elif (( verifier_status == 2 && ${#findings[@]} > 0 )); then
		if grep -Fxq "${#findings[@]} Error(s) Verifying $dll" <<<"$out"; then completed=1; fi
	fi
	if (( ! completed )); then
		echo "VERIFY FAIL  $(basename "$dll") — incomplete or inconsistent verifier result (exit $verifier_status):"
		printf '%s\n' "$out"
		rc=1
		verification_incomplete=1
		continue
	fi
	declare -a newfails=() xfailed=() unverifiable=() unmanaged_pointer=() span_return=()
	for f in "${findings[@]}"; do
		if classify_finding "$f"; then
			case "$FINDING_CLASS" in
				XFAIL) xfailed+=("$f") ;;
				UNVERIFIABLE) unverifiable+=("$f") ;;
				UNMANAGED_POINTER) unmanaged_pointer+=("$f") ;;
				SPAN_RETURN) span_return+=("$f") ;;
			esac
		else
			newfails+=("$f")
		fi
	done
	if (( ${#newfails[@]} == 0 )); then
		summary=""
		if (( ${#xfailed[@]} )); then summary="${#xfailed[@]} XFAIL"; fi
		if (( ${#unverifiable[@]} )); then
			[[ -z "$summary" ]] || summary+=", "
			summary+="${#unverifiable[@]} UNVERIFIABLE"
		fi
		if (( ${#unmanaged_pointer[@]} )); then
			[[ -z "$summary" ]] || summary+=", "
			summary+="${#unmanaged_pointer[@]} UNMANAGED-POINTER"
		fi
		if (( ${#span_return[@]} )); then
			[[ -z "$summary" ]] || summary+=", "
			summary+="${#span_return[@]} SPAN-VERIFIER-LIMIT"
		fi
		[[ -z "$summary" ]] || summary="  ($summary finding(s), all baseline-listed)"
		echo "VERIFY  $(basename "$dll")$summary"
		for f in ${xfailed[@]+"${xfailed[@]}"}; do echo "    XFAIL: $f"; done
		for f in ${unverifiable[@]+"${unverifiable[@]}"}; do echo "    UNVERIFIABLE: $f"; done
		for f in ${unmanaged_pointer[@]+"${unmanaged_pointer[@]}"}; do echo "    UNMANAGED-POINTER: $f"; done
		for f in ${span_return[@]+"${span_return[@]}"}; do echo "    SPAN-VERIFIER-LIMIT: $f"; done
	else
		echo "VERIFY FAIL  $(basename "$dll") — ${#newfails[@]} finding(s) outside the ILVERIFY_XFAIL/ILVERIFY_UNVERIFIABLE baselines:"
		for f in "${newfails[@]}"; do echo "    NEW-FAIL: $f"; done
		rc=1
	fi
	unset newfails xfailed unverifiable unmanaged_pointer span_return
done

# Missing evidence cannot establish that an allowance is stale. Keep the failed verdict without
# advising baseline removal when any assembly's verification did not finish.
if (( verification_incomplete )); then exit "$rc"; fi

# An invocation-local pointer allowance is an assertion that the named unsafe method exists and produces exactly the
# expected ILVerify classification. If it matched nothing, the focused exception is stale or misspelled and must not
# silently turn the verification into an ordinary green run.
allowed_pointer_keys=("${!ALLOWED_UNMANAGED_POINTER[@]}")
if (( ${#allowed_pointer_keys[@]} )); then
	mapfile -t allowed_pointer_keys < <(printf '%s\n' "${allowed_pointer_keys[@]}" | LC_ALL=C sort)
fi
for key in ${allowed_pointer_keys[@]+"${allowed_pointer_keys[@]}"}; do
	[[ -n "${MATCHED_UNMANAGED_POINTER["$key"]+x}" ]] && continue
	echo "VERIFY FAIL  ilverify-unmanaged-pointer:$key — no matching [UnmanagedPointer] finding"
	rc=1
done

# DEAD-KEY VERDICT: every baseline key that masked nothing over the complete emitted set reddens the gate.
# See the header note on why this audit requires the complete emitted set.
if (( audit )); then
	for key in "${!ILVERIFY_SPAN_RETURN[@]}"; do
		[[ -n "${MATCHED_SPAN_RETURN["$key"]+x}" ]] && continue
		echo "FIXED     ilverify-span-return:$key — no matching [ReturnPtrToStack] finding; remove or update the exact verifier-limit entry"
		rc=1
	done
	audit_keys=("${!ILVERIFY_XFAIL[@]}")
	if (( ${#audit_keys[@]} )); then
		mapfile -t audit_keys < <(printf '%s\n' "${audit_keys[@]}" | LC_ALL=C sort)
	fi
	for key in ${audit_keys[@]+"${audit_keys[@]}"}; do
		[[ -n "${MATCHED_XFAIL["$key"]+x}" ]] && continue
		echo "FIXED     ilverify:$key — fixed; remove it from the xfail list"
		rc=1
	done
	audit_keys=("${!ILVERIFY_UNVERIFIABLE[@]}")
	# The four exact rt keys can only be matched by the canonical rt input; an audit over a
	# synthetic or subset input set (the harness self-test, packaged-sdk subset) must not report
	# them FIXED merely because that input is not part of the set. The complete emitted-set audit
	# always includes the canonical rt input and therefore still checks them as dead keys.
	if (( canonical_rt_verified )); then
		audit_keys+=("${!ILVERIFY_UNVERIFIABLE_EXACT[@]}")
	fi
	if (( ${#audit_keys[@]} )); then
		mapfile -t audit_keys < <(printf '%s\n' "${audit_keys[@]}" | LC_ALL=C sort)
	fi
	for key in ${audit_keys[@]+"${audit_keys[@]}"}; do
		[[ -n "${MATCHED_UNVERIFIABLE["$key"]+x}" ]] && continue
		echo "FIXED     ilverify-unverifiable:$key — no matching [Unverifiable] finding; remove it from the unverifiable list"
		rc=1
	done
fi
exit $rc
