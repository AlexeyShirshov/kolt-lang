# Your first program

After [installation](01-installation.md), create and run a console application:

```sh
dotnet new kolt-cli -o hello
cd hello
dotnet run
```

Open Program.kolt and try this:

```kotlin
fun main() {
    println("Hello from Kolt!")
}
```

Run dotnet run again. Build an optimized application with dotnet build -c Release.

The project uses Kolt.Sdk and compiles to a .NET assembly. The released frontend requires Java at build time, not at application runtime.

Next: [ownership and linear types](../guide/ownership/index.md) or [calling .NET](../guide/dotnet-interop.md).
