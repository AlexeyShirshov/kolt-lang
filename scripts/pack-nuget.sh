#!/usr/bin/env bash
# Build the FIVE Kolt NuGet packages into the local feed (build/nuget-feed):
#   Kolt.Sdk       — the MSBuild SDK (Sdk.props/targets; implicit refs to Toolchain + Stdlib)
#   Kolt.Sdk.Mpp   — thin composition SDK: base Kolt.Sdk + KoltMultiplatform=true (expect/actual)
#   Kolt.Toolchain — the compiler: koltc + bir2cir + ilemit + dll2klib + the CLR frontend
#                     stdlib KLIB + the COMPILE-TIME stdlib reference assembly (tools/stdlib/Kolt.Private.Stdlib.dll)
#   Kolt.Stdlib    — the RUNTIME stdlib assembly (lib/net10.0/Kolt.Stdlib.dll, copy-local)
#   Kolt.Templates — `dotnet new` templates
# (There is no separate runtime package.) Version is single-sourced in
# packaging/Kolt.Versions.props (imported by every pack .csproj). Orchestrated by `make pack` (which
# builds the prerequisites first); standalone it builds what is missing OR stale (fingerprint-aware need_*,
# so a klib/stdlib baked by an older toolchain is never shipped, #106). Output: build/nuget-feed (wiped).
# This is the produced stdlib's configuration, independent of the tools' own
# Release builds. Development helpers default to Debug; package production is
# explicitly Release and fingerprints the selected configuration.
export KOLT_BUILD_CONFIGURATION="${KOLT_BUILD_CONFIGURATION:-Release}"
source "$(dirname "$0")/lib.sh"

usage() {
	cat <<EOF
usage: $SCRIPT_NAME
Packs the 5 Kolt NuGet packages into build/nuget-feed.
--prepare-only checks and prepares pack inputs without staging or writing packages.
EOF
}
prepare_only=false
while (( $# )); do
	case "$1" in
		-h|--help) usage; exit 0 ;;
		--prepare-only) prepare_only=true; shift ;;
		*) usage_error "unknown argument '$1'" ;;
	esac
done

FEED="$ROOT/build/nuget-feed"
if ! "$prepare_only"; then rm -rf "$FEED"; mkdir -p "$FEED"; fi

# GUARD (#131): the SDK Sdk.props hardcode a KoltVersion default (copied verbatim into the package; nuspec
# $version$ does NOT reach it) that pins the implicit Toolchain/Stdlib PackageReferences. The repository-root
# global.json also pins the custom SDK versions for every static test project. A stale value silently pulls an OLD
# package set (0.9.5 shipped pulling 0.9.3). Refuse to pack a mismatch — bump both surfaces with the release.
VERPREFIX="$(grep -oE '<KoltVersionPrefix>[^<]+' "$ROOT/packaging/Kolt.Versions.props" | sed 's/.*>//')"
VERSUFFIX="$(grep -oE '<KoltVersionSuffix>[^<]*' "$ROOT/packaging/Kolt.Versions.props" | sed 's/.*>//')"
VERCORE="$VERPREFIX"; [[ -n "$VERSUFFIX" ]] && VERCORE="$VERPREFIX-$VERSUFFIX"
KOTLINVER="$(grep -oE '<KoltKotlinVersion>[^<]+' "$ROOT/packaging/Kolt.Versions.props" | sed 's/.*>//')"
[[ -n "$KOTLINVER" ]] || die "could not read KoltKotlinVersion from packaging/Kolt.Versions.props"
# Provenance (#166): stamp the source commit into every package's <repository>/RepositoryCommit. MSBuild reads
# RepoCommit off the `-p:` below; the nuspec $repoCommit$ token and the Templates csproj RepositoryCommit both
# resolve from it. `unknown` when not in a git checkout (a shallow/exported tree) — never blocks the pack.
COMMIT="$(git -C "$ROOT" rev-parse HEAD 2>/dev/null || echo unknown)"
for sp in packaging/Kolt.Sdk/Sdk/Sdk.props packaging/Kolt.Sdk.Mpp/Sdk/Sdk.props; do
	sv="$(grep -oE "<KoltVersion Condition[^>]*>[^<]+" "$ROOT/$sp" | sed 's/.*>//')"
	[[ "$sv" == "$VERCORE" ]] || die "$sp KoltVersion default ($sv) != release version core ($VERCORE) — bump it, or the SDK will ship with a stale toolchain"
done
# The shipped Toolchain.props is copied verbatim, so its public Kotlin-version property cannot consume the
# pack project's Kolt.Versions.props. Guard the duplicated literal exactly like the SDK's embedded package version.
TC_PROPS="packaging/Kolt.Toolchain/buildShared/Kolt.Toolchain.public.props"
tc_kotlin_ver="$(grep -oE '<KoltKotlinVersion Condition[^>]*>[^<]+' "$ROOT/$TC_PROPS" | sed 's/.*>//')"
[[ "$tc_kotlin_ver" == "$KOTLINVER" ]] \
	|| die "$TC_PROPS KoltKotlinVersion default ($tc_kotlin_ver) != shared Kotlin version ($KOTLINVER) — bump both together"
for sdk in Kolt.Sdk Kolt.Sdk.Mpp; do
	gv="$(sed -n "s/^[[:space:]]*\"$sdk\"[[:space:]]*:[[:space:]]*\"\([^\"]*\)\".*/\1/p" "$ROOT/global.json")"
	[[ "$gv" == "$VERCORE" ]] || die "global.json $sdk version ($gv) != release version core ($VERCORE) — bump it (else tests resolve a stale SDK)"
done

# GUARD (#53): the version/Kotlin-version strings scattered across templates, docs, and nuspec tags drift after a
# release/Kotlin bump because they were hardcoded and ungated. Everything single-sources off Kolt.Versions.props;
# refuse to pack a mismatch. (Template Sdk pin + nuspec kotlin tag are SUBSTITUTED below/at pack; here we assert
# the substitution tokens survive and the un-substitutable DOC fragments are current.)
# (a) The `dotnet new` template project files must keep the KOLT_SDK_VERSION placeholder (substituted at pack time).
TPL_CSPROJ="packaging/Kolt.Templates/content/kolt-cli/KoltApp.csproj"
grep -q 'Kolt\.Sdk/KOLT_SDK_VERSION' "$ROOT/$TPL_CSPROJ" || die "$TPL_CSPROJ lost its 'Kolt.Sdk/KOLT_SDK_VERSION' placeholder — restore it; pack substitutes the release version there"
# The MPP template (#133) ships a global.json pinning BOTH Kolt.Sdk.Mpp and its nested Kolt.Sdk — the only place the
# NuGet nested-SDK resolver reads the base version from, so the scaffolded project builds without hand-writing one.
TPL_MPP_GJ="packaging/Kolt.Templates/content/kolt-mpp/global.json"
grep -q 'KOLT_SDK_VERSION' "$ROOT/$TPL_MPP_GJ" || die "$TPL_MPP_GJ lost its 'KOLT_SDK_VERSION' placeholder — restore it; pack substitutes both SDK pins there"
# (b) The nuspec kotlin tag must be the substitution token, never a hardcoded kotlin-<ver>.
for ns in packaging/Kolt.Toolchain/Kolt.Toolchain.nuspec packaging/Kolt.Stdlib/Kolt.Stdlib.nuspec packaging/Kolt.Sdk/Kolt.Sdk.nuspec packaging/Kolt.Sdk.Mpp/Kolt.Sdk.Mpp.nuspec; do
	grep -q 'kotlin-\$kotlinVersion\$' "$ROOT/$ns" || die "$ns: kotlin tag must be 'kotlin-\$kotlinVersion\$' (nuspec-substituted from KoltKotlinVersion), not a hardcoded version"
	if grep -qE 'kotlin-[0-9]' "$ROOT/$ns"; then die "$ns: hardcoded 'kotlin-<ver>' tag — use 'kotlin-\$kotlinVersion\$'"; fi
done
# (c) The doc `Kolt.Sdk/<ver>` examples cannot be substituted (docs are not packed) — they must match VERCORE.
for doc in README.md docs/user/getting-started.md; do
	grep -q "Kolt\.Sdk/$VERCORE" "$ROOT/$doc" || die "$doc: no 'Kolt.Sdk/$VERCORE' example — its SDK-version fragment drifted from the release core ($VERCORE); bump it"
	stale="$(grep -oE "Kolt\.Sdk/[0-9][^\"< )]*" "$ROOT/$doc" | grep -vFx "Kolt.Sdk/$VERCORE" || true)"
	[[ -z "$stale" ]] || die "$doc: stale SDK-version fragment(s) [$stale] — expected Kolt.Sdk/$VERCORE"
done

# The current Templates install command is a versioned example too; historical
# changelogs and the template substitution placeholders are not current examples.
doc="docs/user/getting-started.md"
template_versions="$(grep -oE 'dotnet[[:space:]]+new[[:space:]]+install[[:space:]]+Kolt\.Templates@[0-9][^"<>[:space:]`]*' "$ROOT/$doc" | sed 's/^.*Kolt\.Templates@/Kolt.Templates@/' || true)"
grep -qFx "Kolt.Templates@$VERCORE" <<< "$template_versions" || die "$doc: no 'dotnet new install Kolt.Templates@$VERCORE' example — bump it to the release core ($VERCORE)"
stale="$(grep -vFx "Kolt.Templates@$VERCORE" <<< "$template_versions" || true)"
[[ -z "$stale" ]] || die "$doc: stale Templates install version(s) [$stale] — expected Kolt.Templates@$VERCORE"

info "build compiler (installDist) + tools"
( cd "$ROOT" && ./gradlew -q :koltc:installDist )
dotnet build "$ROOT/src/compiler/ilemit"    -c Release -o "$ROOT/build/ilemit-bin"    -v q --nologo
dotnet build "$ROOT/src/compiler/bir2cir"   -c Release -o "$ROOT/build/bir2cir-bin"   -v q --nologo
dotnet build "$ROOT/src/compiler/dll2klib"   -c Release -o "$ROOT/build/dll2klib-bin"   -v q --nologo
dotnet build "$ROOT/src/compiler/msbuild"   -c Release -o "$ROOT/build/msbuild-bin"   -v q --nologo

# The CLR FRONTEND stdlib KLIB (koltc -classpath) + the stdlib dll pair are REQUIRED package contents (the shipped
# Kolt.Toolchain.targets needs both dlls: the ref feeds bir2cir's @ClrTypeAlias/@ClrIntrinsic substitution, the rt is
# the app's copy-local runtime). Use the FINGERPRINT-AWARE need_* builders (scripts/lib.sh), NOT a build-if-missing
# guard: the tools were just rebuilt above, so a klib/stdlib baked by an OLDER toolchain must be REBUILT before it
# ships — else pack would package a STALE stdlib against fresh tools (silently-broken user apps, or a false-green
# packaged-SDK gate). need_* hash the tool+source inputs into a sidecar .toolstamp and rebuild on mismatch OR absence,
# preserving the build-only-when-needed fast path (#106/#13).
info "ensure CLR frontend stdlib klib (fingerprint-aware)"
need_fe_klib
info "ensure CLR stdlib (ref + rt) (fingerprint-aware)"
need_stdlib_ref
need_stdlib_rt
[[ -f "$STDLIB_REF_DLL" ]] || die "missing $STDLIB_REF_DLL (scripts/build-stdlib-ref.sh --emit failed?)"
[[ -f "$STDLIB_RT_DLL"  ]] || die "missing $STDLIB_RT_DLL (scripts/build-stdlib-rt.sh --emit failed?)"

if "$prepare_only"; then exit 0; fi

info "build Kolt-authored frontend with stage-0 toolchain"
KOLT_BUILD_CONFIGURATION=Release KOLT_SEMANTIC_OUT="$ROOT/build/package-semantic-core" \
	bash "$ROOT/src/compiler/semantic-core/build.sh"

info "assemble Kolt.Toolchain/tools"
TC="$ROOT/packaging/Kolt.Toolchain/tools"; rm -rf "$TC"; mkdir -p "$TC"
cp -r "$ROOT/src/compiler/koltc/build/install/koltc" "$TC/koltc"
cp "$FE_KLIB" "$TC/kolt-stdlib-clr-frontend.klib"
cp -r "$ROOT/build/ilemit-bin"    "$TC/ilemit"
cp -r "$ROOT/build/bir2cir-bin"   "$TC/bir2cir"
cp -r "$ROOT/build/dll2klib-bin"  "$TC/dll2klib"
cp -r "$ROOT/build/msbuild-bin"   "$TC/msbuild"
mkdir -p "$TC/semantic"
for artifact in Kolt.Semantic.dll Kolt.Semantic.runtimeconfig.json Kolt.Frontend.dll \
	Microsoft.CodeAnalysis.dll Antlr4.Runtime.Standard.dll Kolt.Stdlib.dll; do
	cp "$ROOT/build/package-semantic-core/$artifact" "$TC/semantic/"
done
# The compile-time stdlib REFERENCE assembly rides with the compiler (Kolt.Toolchain.props points
# $(KoltStdlibRefAsm) here; Sdk.props turns it into a non-copy <Reference>).
mkdir -p "$TC/stdlib"
cp "$STDLIB_REF_DLL" "$TC/stdlib/Kolt.Private.Stdlib.dll"

info "assemble Kolt.Stdlib/lib"
SL="$ROOT/packaging/Kolt.Stdlib/lib/net10.0"; rm -rf "$ROOT/packaging/Kolt.Stdlib/lib"; mkdir -p "$SL"
cp "$STDLIB_RT_DLL" "$SL/Kolt.Stdlib.dll"

# Stage the templates with the release SDK version substituted into the `dotnet new` project file (single-sourced
# from Kolt.Versions.props) so the generated project pins the shipping version — never a drifting hardcode (#53).
# Staged as a SIBLING of a copied Kolt.Versions.props so the csproj's `../Kolt.Versions.props` import still resolves.
info "stage Kolt.Templates (substitute Sdk version $VERCORE)"
TPLSTAGE="$ROOT/build/templates-staged"; rm -rf "$TPLSTAGE"; mkdir -p "$TPLSTAGE/Kolt.Templates"
cp "$ROOT/packaging/Kolt.Versions.props" "$TPLSTAGE/Kolt.Versions.props"
# The packaged NuGet readme is imported by the Templates csproj as `../Kolt.README.md` (a sibling of the csproj's
# parent) — stage it next to Kolt.Versions.props so that relative reference resolves in the staged layout too.
cp "$ROOT/packaging/Kolt.README.md" "$TPLSTAGE/Kolt.README.md"
cp -r "$ROOT/packaging/Kolt.Templates/." "$TPLSTAGE/Kolt.Templates/"
sed -i "s|Kolt\.Sdk/KOLT_SDK_VERSION|Kolt.Sdk/$VERCORE|g" "$TPLSTAGE/Kolt.Templates/content/kolt-cli/KoltApp.csproj"
# The MPP template's global.json pins both SDKs to the release version (#133).
sed -i "s|KOLT_SDK_VERSION|$VERCORE|g" "$TPLSTAGE/Kolt.Templates/content/kolt-mpp/global.json"

info "pack Kolt.Toolchain + Kolt.Sdk + Kolt.Sdk.Mpp + Kolt.Stdlib + Kolt.Templates"
dotnet pack "$ROOT/packaging/Kolt.Toolchain/Kolt.Toolchain.pack.csproj" -o "$FEED" -v q --nologo -p:RepoCommit="$COMMIT"
dotnet pack "$ROOT/packaging/Kolt.Sdk/Kolt.Sdk.pack.csproj" -o "$FEED" -v q --nologo -p:RepoCommit="$COMMIT"
dotnet pack "$ROOT/packaging/Kolt.Sdk.Mpp/Kolt.Sdk.Mpp.pack.csproj" -o "$FEED" -v q --nologo -p:RepoCommit="$COMMIT"
dotnet pack "$ROOT/packaging/Kolt.Stdlib/Kolt.Stdlib.pack.csproj" -o "$FEED" -v q --nologo -p:RepoCommit="$COMMIT"
dotnet pack "$TPLSTAGE/Kolt.Templates/Kolt.Templates.csproj" -o "$FEED" -v q --nologo -p:RepoCommit="$COMMIT"

info "feed:"; ls -1 "$FEED"
