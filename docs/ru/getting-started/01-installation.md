# Установка

Для первого опубликованного релиза нужны .NET 10 SDK и совместимая Java (в сборке и CI используется JDK 25). Java нужна при компиляции, но не для запуска готового приложения.

```sh
dotnet --version
java -version
dotnet new install Kolt.Templates@0.1.0
```

Пример фиксирует версию первого релиза. Для новых версий используй номер из [Releases](https://github.com/AlexeyShirshov/kolt-lang/releases). Не смешивай опубликованные пакеты с пакетами из локальной сборки.

Далее: [первая программа](02-quickstart.md).
