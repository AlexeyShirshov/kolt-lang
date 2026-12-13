# Первая программа

После [установки](01-installation.md):

```sh
dotnet new kolt-cli -o hello
cd hello
dotnet run
```

Открой Program.kolt и измени программу:

```kotlin
fun main() {
    println("Hello from Kolt!")
}
```

Снова выполни dotnet run. Оптимизированная сборка — dotnet build -c Release.

Шаблон создаёт проект на Kolt.Sdk. Результат компиляции — обычная .NET-сборка.

Далее: [курс по владению](../guide/ownership/index.md).
