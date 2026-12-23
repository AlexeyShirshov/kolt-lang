# 6. Владение и nullable-типы

[Проект спецификации](index.md) · [English](../../standard/nullability.md) · Рабочий проект

```antlr
nullableOwner
    : 'owned' nullableType
    ;

nullableLoan
    : 'borrowed' 'mutable'? nullableType
    ;

nullableTransferResult
    : 'given' nullableType
    ;
```

## 6.1 Наличие значения и доступ

Если `T` отслеживается, то и `T?` отслеживается. Для `Int?` контроль владения не требуется. При наличии значения заимствование сохраняет [ограничения доступа](borrowing.md) своего режима. Проверка на `null` не восстанавливает доступ после передачи.

```kotlin
obligated class File
fun findFile(path: String): given File?
fun close(file: owned File): Unit

fun processFile(path: String) {
    val file: owned File = findFile(path) ?: return
    defer { close(give file) }
    println(file.readText())
}
```

## 6.2 Обязательство на каждом пути

При отсутствии файла выход происходит до регистрации очистки. Иначе [отложенный блок](defer.md) передаёт файл в `close` при выходе. Запись `null` поверх потенциально открытого файла без погашения или передачи обязательства вызывает ошибку компиляции. Сравнение прежнего владельца с `null` после `give` тоже недопустимо.

Для `Result<T?, E>` вариант `Ok(null)` означает успешный результат без значения. [Префикс `try`](errors.md) передаёт `Err` до проверки наличия значения.

[Предложения P006](../proposals/index.md) · [Решения D006](../decisions/index.md) · [Руководство](../../../ru/guide/nullability.md)
