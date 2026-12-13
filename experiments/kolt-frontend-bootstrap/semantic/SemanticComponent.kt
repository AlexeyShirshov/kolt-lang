package S2Slice

// S2 stage-1 semantic component (campaign issue-65-frontend-bootstrap, step S2).
// Kolt-authored: performs binding, type checking and BIR (module JSON) construction
// for a tiny subset, from syntactic facts transported by the C# host (the #49 parser
// AST shape and the stdlib println declaration identity). The host makes no semantic
// decision: every admissibility verdict below (operand/argument/local/return types,
// name and function resolution, duplicates, operator set) is decided here, and only
// then is BIR JSON constructed. Shapes mirror the backend-accepted BIR the #49
// prototype's BirEmitter produces (experiments/csharp-frontend/.../Backend/BirEmitter.cs),
// including declaration-id conventions; the unchanged bir2cir/ilemit consume the result.
//
// Subset: functions returning Int/Boolean/Unit; Int/Boolean params (<= 2 args at call
// sites); locals `val x: Int = <expr>` (type may be omitted = inferred from init);
// return expressions; binary + - * / over Int; calls to previously declared functions;
// println(<expr>) / println(). Declare-before-use, as in the S1 probe.

class SemanticComponent {
    private var fileClass: String = ""
    private var registry: String = "" // entries ";name#<retChar><paramChars>"
    private var methodsJson: String = ""
    private var methodCount: Int = 0

    // pending function registration (declareFunction -> addParam* -> commitFunction)
    private var pendName: String = ""
    private var pendRetChar: String = ""
    private var pendParamsJson: String = ""
    private var pendParamChars: String = ""
    private var pendNames: String = "" // "a;b;"
    private var pendScope: String = "" // "a:kotlin.Int;b:kotlin.Int;"
    private var pendParamCount: Int = 0
    private var pendActive: Boolean = false

    // function currently being bound (beginFunction -> bind* -> endFunction)
    private var curName: String = ""
    private var curRetFqn: String = ""
    private var curParamsJson: String = ""
    private var curParamCount: Int = 0
    private var curBody: String = ""
    private var curBodyCount: Int = 0
    private var scope: String = ""

    fun probeId(): String {
        return "kolt-s2-semantic-v1"
    }

    private fun charOfType(typeName: String): String {
        if (typeName == "Int") {
            return "I"
        }
        if (typeName == "Boolean") {
            return "B"
        }
        if (typeName == "Unit") {
            return "U"
        }
        return "?"
    }

    private fun fqnOfChar(c: String): String {
        if (c == "I") {
            return "kotlin.Int"
        }
        if (c == "B") {
            return "kotlin.Boolean"
        }
        if (c == "U") {
            return "kotlin.Unit"
        }
        return ""
    }

    private fun typeNode(fqn: String): String {
        return "{\"t\":\"fqn\",\"name\":\"" + fqn + "\"}"
    }

    // JSON string escaping for every dynamic value interpolated into BIR text below:
    // quotes, backslashes and control chars are escaped so the emitted document stays
    // valid JSON and values round-trip through a JSON parser unchanged (defect
    // s2-fileclass-json-escaping: fileClass derives from the source basename).
    private fun jsonEscape(s: String): String {
        var out = ""
        var i = 0
        while (i < s.length) {
            val ch = s.substring(i, i + 1)[0]
            if (ch == '"') {
                out = out + "\\\""
            } else if (ch == '\\') {
                out = out + "\\\\"
            } else if (ch == '\n') {
                out = out + "\\n"
            } else if (ch == '\r') {
                out = out + "\\r"
            } else if (ch == '\t') {
                out = out + "\\t"
            } else if (ch < ' ') {
                out = out + "\\u00" + hexDigit(ch.code / 16) + hexDigit(ch.code % 16)
            } else {
                out = out + ch
            }
            i = i + 1
        }
        return out
    }

    private fun hexDigit(v: Int): String {
        return "0123456789abcdef".substring(v, v + 1)
    }

    private fun lookupCode(name: String): String {
        val needle = ";" + name + "#"
        val idx = registry.indexOf(needle)
        if (idx < 0) {
            return ""
        }
        val start = idx + needle.length
        var end = start
        while (end < registry.length && registry.substring(end, end + 1) != ";") {
            end = end + 1
        }
        return registry.substring(start, end)
    }

    private fun ownDeclarationId(name: String, arity: Int): String {
        return "kolt-spike-v1:" + jsonEscape(fileClass) + "." + jsonEscape(name) + "/" + arity
    }

    private fun appendStmt(stmt: String): String {
        if (curBodyCount > 0) {
            curBody = curBody + "," + stmt
        } else {
            curBody = stmt
        }
        curBodyCount = curBodyCount + 1
        return stmt
    }

    private fun scopeTypeOf(name: String): String {
        if (scope.contains(name + ":kotlin.Int;")) {
            return "kotlin.Int"
        }
        if (scope.contains(name + ":kotlin.Boolean;")) {
            return "kotlin.Boolean"
        }
        if (scope.contains(name + ":kotlin.Unit;")) {
            return "kotlin.Unit"
        }
        return ""
    }

    fun beginFile(fileClassName: String): String {
        if (fileClassName.length == 0) {
            return "ERROR: empty file class name"
        }
        fileClass = fileClassName
        registry = ""
        methodsJson = ""
        methodCount = 0
        pendActive = false
        curName = ""
        return "OK"
    }

    fun declareFunction(name: String, retTypeName: String): String {
        if (name.length == 0) {
            return "ERROR: empty function name"
        }
        val retChar = charOfType(retTypeName)
        if (retChar == "?") {
            return "ERROR: unsupported return type '" + retTypeName + "' for function '" + name + "' (subset: Int, Boolean, Unit)"
        }
        if (lookupCode(name).length > 0) {
            return "ERROR: duplicate function '" + name + "'"
        }
        pendName = name
        pendRetChar = retChar
        pendParamsJson = ""
        pendParamChars = ""
        pendNames = ""
        pendScope = ""
        pendParamCount = 0
        pendActive = true
        return "OK"
    }

    fun addParam(paramName: String, paramTypeName: String): String {
        if (!pendActive) {
            return "ERROR: internal: addParam without declareFunction"
        }
        if (paramName.length == 0) {
            return "ERROR: empty parameter name in function '" + pendName + "'"
        }
        val c = charOfType(paramTypeName)
        if (c == "?" || c == "U") {
            return "ERROR: unsupported parameter type '" + paramTypeName + "' for parameter '" + paramName + "' (subset: Int, Boolean)"
        }
        if (pendNames.contains(paramName + ";")) {
            return "ERROR: duplicate parameter '" + paramName + "' in function '" + pendName + "'"
        }
        val entry = "{\"name\":\"" + jsonEscape(paramName) + "\",\"type\":" + typeNode(fqnOfChar(c)) + "}"
        if (pendParamCount > 0) {
            pendParamsJson = pendParamsJson + "," + entry
        } else {
            pendParamsJson = entry
        }
        pendParamChars = pendParamChars + c
        pendNames = pendNames + paramName + ";"
        pendScope = pendScope + paramName + ":" + fqnOfChar(c) + ";"
        pendParamCount = pendParamCount + 1
        return "OK"
    }

    fun commitFunction(): String {
        if (!pendActive) {
            return "ERROR: internal: commitFunction without declareFunction"
        }
        registry = registry + ";" + pendName + "#" + pendRetChar + pendParamChars
        pendActive = false
        return "OK"
    }

    fun beginFunction(name: String): String {
        val code = lookupCode(name)
        if (code.length == 0) {
            return "ERROR: unresolved function '" + name + "'"
        }
        curName = name
        curRetFqn = fqnOfChar(code.substring(0, 1))
        curParamsJson = pendParamsJson
        curParamCount = pendParamCount
        scope = pendScope
        curBody = ""
        curBodyCount = 0
        return "OK"
    }

    fun exprIntLiteral(value: Int): String {
        return "kotlin.Int|{\"k\":\"const\",\"type\":{\"t\":\"fqn\",\"name\":\"kotlin.Int\"},\"value\":" + value + "}"
    }

    fun exprBoolLiteral(value: Boolean): String {
        var text = "false"
        if (value) {
            text = "true"
        }
        return "kotlin.Boolean|{\"k\":\"const\",\"type\":{\"t\":\"fqn\",\"name\":\"kotlin.Boolean\"},\"value\":" + text + "}"
    }

    fun exprNameRef(name: String): String {
        val t = scopeTypeOf(name)
        if (t.length == 0) {
            return "ERROR: unresolved name '" + name + "' in function '" + curName + "'"
        }
        return t + "|{\"k\":\"local\",\"name\":\"" + jsonEscape(name) + "\"}"
    }

    fun exprBinary(op: String, lhsType: String, lhsBir: String, rhsType: String, rhsBir: String): String {
        if (op != "+" && op != "-" && op != "*" && op != "/") {
            return "ERROR: unsupported operator '" + op + "' (subset: + - * /)"
        }
        if (lhsType != "kotlin.Int" || rhsType != "kotlin.Int") {
            return "ERROR: operator '" + op + "' requires Int operands, got " + lhsType + " and " + rhsType
        }
        return "kotlin.Int|{\"k\":\"binOp\",\"op\":\"" + jsonEscape(op) + "\",\"lhs\":" + lhsBir + ",\"rhs\":" + rhsBir + "}"
    }

    private fun callCode(name: String, arity: Int): String {
        val code = lookupCode(name)
        if (code.length == 0) {
            return ""
        }
        if (code.length - 1 != arity) {
            return "ARITY"
        }
        return code
    }

    private fun argTypeError(name: String, argIndex: Int, expectedChar: String, actualType: String): String {
        return "ERROR: type mismatch: argument " + argIndex + " of '" + name + "' expects " + fqnOfChar(expectedChar) + " but got " + actualType
    }

    private fun callStaticBir(name: String, arity: Int, sigJson: String, argsJson: String): String {
        return "{\"k\":\"callStatic\",\"owner\":{\"t\":\"fqn\",\"name\":\"" + jsonEscape(fileClass) + "\"},\"method\":\"" + jsonEscape(name) + "\",\"declarationId\":\"" + ownDeclarationId(name, arity) + "\",\"sig\":[" + sigJson + "],\"args\":[" + argsJson + "]}"
    }

    fun exprCall0(name: String): String {
        val code = callCode(name, 0)
        if (code.length == 0) {
            return "ERROR: unresolved function '" + name + "'"
        }
        if (code == "ARITY") {
            return "ERROR: function '" + name + "' called with 0 argument(s) but its declaration takes a different number"
        }
        return fqnOfChar(code.substring(0, 1)) + "|" + callStaticBir(name, 0, "", "")
    }

    fun exprCall1(name: String, arg1Type: String, arg1Bir: String): String {
        val code = callCode(name, 1)
        if (code.length == 0) {
            return "ERROR: unresolved function '" + name + "'"
        }
        if (code == "ARITY") {
            return "ERROR: function '" + name + "' called with 1 argument(s) but its declaration takes a different number"
        }
        val expected1 = code.substring(1, 2)
        if (arg1Type != fqnOfChar(expected1)) {
            return argTypeError(name, 1, expected1, arg1Type)
        }
        val sig = typeNode(fqnOfChar(expected1))
        return fqnOfChar(code.substring(0, 1)) + "|" + callStaticBir(name, 1, sig, arg1Bir)
    }

    fun exprCall2(name: String, arg1Type: String, arg1Bir: String, arg2Type: String, arg2Bir: String): String {
        val code = callCode(name, 2)
        if (code.length == 0) {
            return "ERROR: unresolved function '" + name + "'"
        }
        if (code == "ARITY") {
            return "ERROR: function '" + name + "' called with 2 argument(s) but its declaration takes a different number"
        }
        val expected1 = code.substring(1, 2)
        val expected2 = code.substring(2, 3)
        if (arg1Type != fqnOfChar(expected1)) {
            return argTypeError(name, 1, expected1, arg1Type)
        }
        if (arg2Type != fqnOfChar(expected2)) {
            return argTypeError(name, 2, expected2, arg2Type)
        }
        val sig = typeNode(fqnOfChar(expected1)) + "," + typeNode(fqnOfChar(expected2))
        return fqnOfChar(code.substring(0, 1)) + "|" + callStaticBir(name, 2, sig, arg1Bir + "," + arg2Bir)
    }

    fun exprPrintln(declId: String, argType: String, argBir: String): String {
        if (declId.indexOf("kolt-declaration-v1:") != 0) {
            return "ERROR: missing or invalid println declaration identity from the stdlib reference"
        }
        if (argType != "kotlin.Int" && argType != "kotlin.Boolean") {
            return "ERROR: println argument type '" + argType + "' is outside the supported subset (Int, Boolean)"
        }
        val sig = "{\"t\":\"nullable\",\"of\":{\"t\":\"fqn\",\"name\":\"kotlin.Any\"}}"
        val bir = "{\"k\":\"callStatic\",\"owner\":{\"t\":\"fqn\",\"name\":\"kotlin.io.ConsoleKt\"},\"method\":\"println\",\"declarationId\":\"" + jsonEscape(declId) + "\",\"sig\":[" + sig + "],\"args\":[" + argBir + "]}"
        return "kotlin.Unit|" + bir
    }

    fun exprPrintln0(declId: String): String {
        if (declId.indexOf("kolt-declaration-v1:") != 0) {
            return "ERROR: missing or invalid println declaration identity from the stdlib reference"
        }
        val bir = "{\"k\":\"callStatic\",\"owner\":{\"t\":\"fqn\",\"name\":\"kotlin.io.ConsoleKt\"},\"method\":\"println\",\"declarationId\":\"" + jsonEscape(declId) + "\",\"sig\":[],\"args\":[]}"
        return "kotlin.Unit|" + bir
    }

    fun bindLocal(varName: String, declaredTypeName: String, initType: String, initBir: String): String {
        var declFqn = ""
        if (declaredTypeName.length == 0) {
            if (initType != "kotlin.Int" && initType != "kotlin.Boolean") {
                return "ERROR: cannot infer a supported type for local '" + varName + "' from initializer type " + initType
            }
            declFqn = initType
        } else {
            val c = charOfType(declaredTypeName)
            if (c == "?" || c == "U") {
                return "ERROR: unsupported type '" + declaredTypeName + "' for local '" + varName + "' (subset: Int, Boolean)"
            }
            declFqn = fqnOfChar(c)
        }
        if (initType != declFqn) {
            return "ERROR: type mismatch: local '" + varName + "' declared " + declFqn + " but initializer has type " + initType
        }
        if (scope.contains(varName + ":")) {
            return "ERROR: duplicate local '" + varName + "' in function '" + curName + "'"
        }
        scope = scope + varName + ":" + declFqn + ";"
        val stmt = "{\"k\":\"var\",\"name\":\"" + jsonEscape(varName) + "\",\"type\":" + typeNode(declFqn) + ",\"init\":" + initBir + "}"
        return appendStmt(stmt)
    }

    fun bindReturn(exprType: String, exprBir: String): String {
        if (exprType != curRetFqn) {
            return "ERROR: type mismatch: return in '" + curName + "' expects " + curRetFqn + " but got " + exprType
        }
        return appendStmt("{\"k\":\"return\",\"value\":" + exprBir + "}")
    }

    fun bindReturnUnit(): String {
        if (curRetFqn != "kotlin.Unit") {
            return "ERROR: return without a value in '" + curName + "' which must return " + curRetFqn
        }
        return appendStmt("{\"k\":\"return\"}")
    }

    fun bindExprStmt(exprType: String, exprBir: String): String {
        if (exprType != "kotlin.Unit") {
            return "ERROR: expression statement in '" + curName + "' has type " + exprType + ", expected kotlin.Unit"
        }
        return appendStmt("{\"k\":\"exprStmt\",\"expr\":" + exprBir + "}")
    }

    fun endFunction(): String {
        var method = "{\"name\":\"" + jsonEscape(curName) + "\",\"static\":true,\"declarationId\":\"" + ownDeclarationId(curName, curParamCount) + "\",\"params\":[" + curParamsJson + "],\"ret\":" + typeNode(curRetFqn) + ",\"body\":[" + curBody + "]"
        if (curName == "main" && curParamCount == 0) {
            method = method + ",\"entryPoint\":true"
        }
        method = method + "}"
        if (methodCount > 0) {
            methodsJson = methodsJson + "," + method
        } else {
            methodsJson = method
        }
        methodCount = methodCount + 1
        curName = ""
        return method
    }

    fun finishFile(): String {
        if (methodCount == 0) {
            return "ERROR: no functions were bound for file class '" + fileClass + "'"
        }
        return "{\"fileClass\":\"" + jsonEscape(fileClass) + "\",\"fields\":[],\"properties\":[],\"types\":[],\"refTypes\":[],\"typeAliases\":[],\"methods\":[" + methodsJson + "]}"
    }
}

fun main() {
    println(SemanticComponent().probeId())
}
