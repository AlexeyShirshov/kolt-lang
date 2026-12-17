# Асинхронные вызовы и задачи .NET

[English](../../guide/async.md)

> Проект Kolt. Примеры описывают эксперименты. Поддержка в выпущенном компиляторе пока не подтверждена.

## Какие вызовы могут приостановить функцию?

```kotlin
interface FileReader {
    suspend fun read(path: String): ByteArray
    fun readSync(path: String): ByteArray
}

fun load(reader: FileReader, path: String): ByteArray =
    reader.read(path)

fun size(reader: FileReader, path: String): Int =
    load(reader, path).size

fun sizeSync(reader: FileReader, path: String): Int =
    reader.readSync(path).size
```

Интерфейс разрешает `read` приостанавливаться. Компилятор выводит `suspend` сначала для `load`, затем для `size`, даже если обе функции публичные. Каждая получает готовое значение в порядке записи вызовов. Само наличие `suspend` не запускает отдельную задачу. `readSync` может заблокировать поток. Его вызов не добавляет `suspend` функции `sizeSync`.

На границе модулей компилятор узнаёт об эффекте из метаданных. Реализация синхронного метода интерфейса не может самовольно добавить приостановку.

## Как запустить два чтения до ожидания

```kotlin
import System.IO.File
import System.Threading.Tasks.Task

fun start(path: String): Task<String> =
    File.ReadAllTextAsync(path)

fun readBoth() {
    val first = start("first.txt")
    val second = start("second.txt")
    val completed = Task.WhenAny(first, second).await()
    val other = if (completed === first) second else first

    println(completed.await())
    println(other.await())
}
```

При успешном чтении сначала выводится содержимое файла, задачу которого выбрал `WhenAny`. Функция `start` возвращает задачу без ожидания. Из этих двух функций только `readBoth` получает эффект `suspend`.

Первый `await()` извлекает из `Task<Task<String>>` задачу `Task<String>`. Она уже завершилась. Её собственный `await()` возвращает текст либо сообщает об ошибке или отмене. Второе чтение продолжается независимо. При ошибке первой задачи этот короткий пример завершится досрочно. Если до обработки ошибки нужно дождаться обеих операций, используй `Task.WhenAll(first, second).await()`.

Для `Task` и `ValueTask` успешный результат ожидания имеет тип `Unit`. Для `Task<T>` и `ValueTask<T>` результат имеет тип `T`. Один экземпляр `ValueTask` ожидай только один раз.

## Что сохраняется при приостановке?

```kotlin
import InteropProbe.Reader

fun readValue(seed: Int): Int {
    val task = Reader.ReadAsync()
    val value = task.await()
    return seed + value
}
```

Тестовый метод возвращает задачу .NET типа `Task<Int>`. Если она уже завершилась, выполнение может продолжиться сразу. Иначе нативная корутина сохраняет `seed` и освобождает поток. После завершения задачи та же корутина может продолжить работу на другом потоке ОС. При `seed = 7` и результате чтения 35 оба пути должны вернуть 42.

Если чтение получило исключительное заимствование буфера, владелец не может использовать или освобождать его, пока операция обращается к памяти. Запрос отмены сам по себе не завершает заимствование. Нельзя сохранять указатель на локальную переменную в уже завершившемся кадре стека.

[Ошибки и Result](errors.md) · [#104](https://github.com/AlexeyShirshov/kolt-lang/issues/104) · [#105](https://github.com/AlexeyShirshov/kolt-lang/issues/105)
