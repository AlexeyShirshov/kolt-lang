#!/usr/bin/env bash
set -euo pipefail

feed="$(realpath "${1:?pass the prebuilt Kolt package feed}")"
version="${2:?pass the exact Kolt package version}"
case "$version" in *[!a-zA-Z0-9.+-]*) exit 2;; esac
if command -v java || [[ -n "${JAVA_HOME:-}" ]]; then
    echo "This gate requires a .NET-only environment with no Java on PATH" >&2
    exit 1
fi
printf 'Java absent; exact package version: %s\n' "$version"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work"/{feed,app,kolt,clr}
for package in Kolt.{Sdk,Sdk.Mpp,Toolchain,Stdlib,Templates}; do
    cp "$feed/$package.$version.nupkg" "$work/feed/"
done
cd "$work"
printf '%s\n' '{"sdk":{"version":"10.0.100","rollForward":"latestFeature","allowPrerelease":false}}' > global.json
dotnet --info
export NUGET_PACKAGES="$work/packages" DOTNET_CLI_HOME="$work/home"
export NUGET_HTTP_CACHE_PATH="$work/http-cache" DOTNET_NOLOGO=1 DOTNET_CLI_TELEMETRY_OPTOUT=1
test ! -e "$NUGET_PACKAGES"
cat > NuGet.Config <<'EOF'
<configuration><packageSources><clear/><add key="isolated" value="./feed"/></packageSources></configuration>
EOF
cat > clr/Clr.csproj <<'EOF'
<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup></Project>
EOF
printf '%s\n' 'namespace External; public static class Math { public static int Add(int a, int b) => a + b; }' > clr/Math.cs
cat > kolt/KoltLib.csproj <<EOF
<Project Sdk="Kolt.Sdk/$version">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework><KoltFrontend>DotNet</KoltFrontend></PropertyGroup>
</Project>
EOF
printf '%s\n' 'package lib' 'fun answer(): Int { return 40 }' > kolt/Answer.kolt
cat > app/App.csproj <<EOF
<Project Sdk="Kolt.Sdk/$version">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework><OutputType>Exe</OutputType><KoltFrontend>DotNet</KoltFrontend></PropertyGroup>
  <ItemGroup><ProjectReference Include="../kolt/KoltLib.csproj"/><ProjectReference Include="../clr/Clr.csproj"/></ItemGroup>
</Project>
EOF
printf '%s\n' 'import lib.answer' 'import External.Math.Add' 'fun main() { println(Add(answer(), 2)) }' > app/Main.kolt
# Missing overrides cannot be used successfully by the selected path. No JVM/KLIB
# tool path is needed, including when the frontend reports an error.
build=(dotnet build app/App.csproj -c Release -p:NuGetAudit=false "-p:KoltCompiler=$work/no-koltc" "-p:KoltDll2Klib=$work/no-dll2klib")
"${build[@]}"
test "$(dotnet app/bin/Release/net10.0/App.dll)" = 42
echo 'packaged cross-project execution: 42'
printf '%s\n' 'fun main() { val x: Int; println(x) }' > app/Main.kolt
if "${build[@]}" --no-restore > refused.log 2>&1; then
    echo 'expected the DotNet frontend to reject a read before assignment' >&2
    exit 1
fi
cat refused.log
grep -F 'Kolt: DotNet frontend compiling' refused.log
grep -E 'Main\.kolt.*KSE0027|KSE0027.*Main\.kolt' refused.log
if grep -E 'no-koltc|no-dll2klib|JAVA_HOME|:installDist' refused.log; then
    echo 'legacy invocation observed' >&2
    exit 1
fi
printf '%s\n' 'fun main( {' > app/Main.kolt
if "${build[@]}" --no-restore > syntax.log 2>&1; then
    echo 'expected the DotNet frontend to reject malformed syntax' >&2
    exit 1
fi
cat syntax.log
grep -F 'Kolt: DotNet frontend compiling' syntax.log
grep -E 'Main\.kolt.*KFE[0-9]+|KFE[0-9]+.*Main\.kolt' syntax.log
echo 'packaged scenarios: executed=3 succeeded=3 skipped=0'
