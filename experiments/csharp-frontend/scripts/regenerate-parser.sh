#!/usr/bin/env bash
# Regenerate the committed C# parser sources from the adapted Kotlin grammar.
#
# Requires: a Java runtime (`java` on PATH, or $JAVA_BIN) and curl.
# The ANTLR tool jar is pinned by URL + sha256 and downloaded to a cache dir
# ($ANTLR_CACHE, default ${XDG_CACHE_HOME:-~/.cache}/kolt-frontend-spike) when missing.
# Ordinary builds of the spike do NOT run this script: generated sources are committed.
set -euo pipefail

SPIKE_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
GRAMMAR_DIR="$SPIKE_ROOT/grammar"
GEN_DIR="$SPIKE_ROOT/src/Kolt.Frontend.Prototype/Generated"
PACKAGE="Kolt.Frontend.Prototype.Grammar"

ANTLR_VERSION="4.13.2"
ANTLR_JAR_URL="https://www.antlr.org/download/antlr-${ANTLR_VERSION}-complete.jar"
ANTLR_JAR_SHA256="eae2dfa119a64327444672aff63e9ec35a20180dc5b8090b7a6ab85125df4d76"
CACHE_DIR="${ANTLR_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/kolt-frontend-spike}"
ANTLR_JAR="$CACHE_DIR/antlr-${ANTLR_VERSION}-complete.jar"
JAVA_BIN="${JAVA_BIN:-java}"

command -v "$JAVA_BIN" >/dev/null 2>&1 || command -v "$(basename "$JAVA_BIN")" >/dev/null 2>&1 || {
	echo "regenerate-parser.sh: java not found (set JAVA_BIN to a java binary)" >&2
	exit 1
}

if [[ ! -f "$ANTLR_JAR" ]]; then
	mkdir -p "$CACHE_DIR"
	echo "downloading $ANTLR_JAR_URL" >&2
	curl -fsSL "$ANTLR_JAR_URL" -o "$ANTLR_JAR"
fi
echo "$ANTLR_JAR_SHA256  $ANTLR_JAR" | sha256sum -c - >/dev/null || {
	echo "regenerate-parser.sh: ANTLR jar sha256 mismatch: $ANTLR_JAR" >&2
	exit 1
}

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# Lexer first: the parser needs the lexer's .tokens file (-lib).
"$JAVA_BIN" -jar "$ANTLR_JAR" -Dlanguage=CSharp -visitor -no-listener \
	-package "$PACKAGE" -o "$WORK" "$GRAMMAR_DIR/KotlinLexer.g4"
"$JAVA_BIN" -jar "$ANTLR_JAR" -Dlanguage=CSharp -visitor -no-listener \
	-package "$PACKAGE" -lib "$WORK" -o "$WORK" "$GRAMMAR_DIR/KotlinParser.g4"

mkdir -p "$GEN_DIR"
for f in KotlinLexer.cs KotlinParser.cs KotlinParserBaseVisitor.cs KotlinParserVisitor.cs; do
	cp "$WORK/$f" "$GEN_DIR/$f"
done
echo "regenerated $GEN_DIR (package $PACKAGE)" >&2
