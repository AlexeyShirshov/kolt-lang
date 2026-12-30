# Build and run the standalone GC control

Use this Linux x64 experiment to build the Microsoft standalone garbage
collector (GC), load it into its matching unmodified .NET runtime, and compare
ordinary managed array behavior with the stock collector. This is not a
go/no-go report. Neither run uses NoEscape or releases any array early.

## Before you begin

Use Ubuntu 22.04 x64 with Git, `curl`, `jq`, `dpkg-deb`, GNU Make, binutils,
GCC/G++ 11 and CMake. The reference run used GCC/G++ 11.4.0, binutils 2.38,
CMake 4.4.4 and .NET SDK 10.0.401. Use the SDK only to compile the probe.
Run it with the separate runtime downloaded in the next section. The commands
do not install packages or replace system or SDK files.

## Verify the publisher's source and runtime pair

1. From this directory, create a scratch directory and fetch the exact source:

   ```sh
   probe=$PWD
   work=$(mktemp -d)
   vmr=b0f34d51fccc69fd334253924abd8d6853fad7aa
   upstream=60629d14374c56f1cb51819049ad1fa529307f8d
   git init "$work/vmr"
   git -C "$work/vmr" fetch --depth 1 --filter=blob:none \
     https://github.com/dotnet/dotnet.git "$vmr"
   git -C "$work/vmr" sparse-checkout set src/runtime
   git -C "$work/vmr" checkout --detach "$vmr"
   test "$(git -C "$work/vmr" rev-parse HEAD)" = "$vmr"
   git -C "$work/vmr" show HEAD:src/source-manifest.json |
     grep -A2 '"path": "runtime"'
   git -C "$work/vmr" rev-parse HEAD:src/runtime/src/coreclr/gc
   ```

   Check that the manifest names `https://github.com/dotnet/runtime` and
   `60629d14374c56f1cb51819049ad1fa529307f8d`. Expect the GC tree
   `54056e339d9698d195dfd030a64bc27bebf02c47`. The manifest is part of the
   publisher's [exact virtual monorepo (VMR) commit][vmr]; it maps the runtime
   subtree to the upstream revision. Build from that subtree, not a tag chosen
   by version number.

2. Download the Linux x64 runtime archive and verify its SHA-512 from the
   [publisher's .NET 10 release metadata][metadata]:

   ```sh
   archive="$work/runtime.tar.gz"
   release=https://builds.dotnet.microsoft.com/dotnet/Runtime/10.0.0
   curl -fSL "$release/dotnet-runtime-10.0.0-linux-x64.tar.gz" -o "$archive"
   hash=0ae89668345e85a3c4977cd72e94480e0558baea494bffeaf698bb5be400b8ca78b6b58f8a1024e7d221cbcdfbe6810372e72edb611cd3c5004c9792ea8940b2
   printf '%s  %s\n' "$hash" "$archive" | sha512sum -c -
   mkdir "$work/dotnet"
   tar -xf "$archive" -C "$work/dotnet"
   framework="$work/dotnet/shared/Microsoft.NETCore.App/10.0.0"
   test "$(head -1 "$framework/.version")" = "$vmr"
   for lib in libcoreclr.so libclrjit.so System.Private.CoreLib.dll; do
     strings "$framework/$lib" | grep -F "$vmr" || exit 1
   done
   ```

   Expect the VMR revision in `.version`, CoreCLR, the JIT and CoreLib.
   The native version stamp is `10.0.25.52411`.

## Build the collector

1. In scratch, extract the build prerequisites without installing them:

   ```sh
   mkdir "$work/deps"
   cd "$work/deps"
   apt-get download libicu-dev=70.1-2ubuntu1.2 \
     libkrb5-dev=1.19.2-2ubuntu0.13 krb5-multidev=1.19.2-2ubuntu0.13 \
     liblttng-ust-dev=2.13.1-1ubuntu1 liblttng-ust1=2.13.1-1ubuntu1 \
     liburcu-dev=0.13.1-1 zlib1g-dev=1:1.2.11.dfsg-2ubuntu9.2
   for deb in ./*.deb; do dpkg-deb -x "$deb" root || exit; done
   deps="$work/deps/root/usr"
   includes="$deps/include:$deps/include/x86_64-linux-gnu:$deps/include/mit-krb5"
   ```

   If a pinned version has moved out of your APT index, obtain that package
   version from an Ubuntu archive. The configure step also uses the host's
   `/usr/lib/x86_64-linux-gnu/libgssapi_krb5.so.2`.

2. From the runtime subtree, configure Release and build only `clrgc`:

   ```sh
   cd "$work/vmr/src/runtime"
   env CPATH="$includes" CMAKE_INCLUDE_PATH="$deps/include" \
     CMAKE_LIBRARY_PATH="$deps/lib/x86_64-linux-gnu" \
     ./src/coreclr/build-runtime.sh -release -gcc -numproc 1 -configureonly \
     -subdir clean -cmakeargs \
     -DLIBGSS=/usr/lib/x86_64-linux-gnu/libgssapi_krb5.so.2
   obj=artifacts/obj/coreclr/linux.x64.Release/clean
   env CPATH="$includes" \
     cmake --build "$obj" --target clrgc --parallel 1
   gc="$PWD/$obj/gc/libclrgc.so"
   sha256sum "$gc" "$framework/libclrgc.so"
   readelf -n "$gc"
   git diff --exit-code HEAD -- .
   ```

   Keep the build log, SHA-256 and ELF Build ID. Check that the two collector
   digests differ. Do not use the shipped `libclrgc.so` as the experiment's
   collector. A local rebuild need not be byte-for-byte identical to another
   build: verify the bytes from the build you actually run.

## Run and compare both modes

1. Build the probe with the SDK and prepare a separate runtime configuration:

   ```sh
   dotnet build "$probe/Probe.csproj" -c Release \
     --artifacts-path "$work/probe" -p:Nullable=enable
   app="$work/probe/bin/Probe/release"
   jq --arg gc "$gc" \
     '.runtimeOptions.configProperties["System.GC.Path"] = $gc' \
     "$app/Probe.runtimeconfig.json" > "$work/standalone.runtimeconfig.json"
   ```

2. Run both modes on the downloaded runtime, using the original and modified
   configurations respectively:

   ```sh
   find "$framework" -type f -print0 | sort -z |
     xargs -0 sha256sum > "$work/framework.before"
   env -i PATH=/usr/bin:/bin "$work/dotnet/dotnet" exec \
     --runtimeconfig "$app/Probe.runtimeconfig.json" "$app/Probe.dll" \
     > "$work/stock.log"
   env -i PATH=/usr/bin:/bin "$work/dotnet/dotnet" exec \
     --runtimeconfig "$work/standalone.runtimeconfig.json" "$app/Probe.dll" \
     > "$work/standalone.log"
   sha256sum --check "$work/framework.before"
   ```

3. Check the observations. Both processes must exit `0` and log the same
   CoreCLR and JIT paths from `/proc/self/maps`, and the same CoreLib path.
   The stock log must have no `libclrgc.so` mapping. The standalone log must
   map the exact built collector path. Compare the mapping's device and inode
   fields with that file, and check its digest against the recorded build
   digest. A setting alone or a mapping of the shipped library does not count.

   Each log must show 33 `sort_call` → `sort_return` → `owner_read` sequences
   for real `System.Int32[]` arrays and `cases=33; length=4096`. The last
   array has an external strong root. After the non-inlined owner returns,
   a blocking gen2 collection must increment the collection count by at
   least one, and the reader must find the same sorted array through the
   external root.

## Limits

The paired run checks loading and normal GC behavior. It does not identify
the allocation branch taken by a particular `newarr`, establish a NoEscape
allocation domain, measure performance, or demonstrate reclamation safety.

[vmr]: https://github.com/dotnet/dotnet/blob/b0f34d51fccc69fd334253924abd8d6853fad7aa/src/source-manifest.json
[metadata]: https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json
