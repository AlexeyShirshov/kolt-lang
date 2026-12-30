#!/usr/bin/env bash
# Regenerate the committed C# parser sources from the adapted Kotlin grammar.
#
# This is the ONLY command in the .NET frontend component that requires Java.
# Ordinary builds and tests consume the committed files under ../Generated/.
#
# Requires: a Java runtime (`java` on PATH, or $JAVA_BIN) and curl.
# The ANTLR tool jar is pinned by URL + sha256 and downloaded to a cache dir
# ($ANTLR_CACHE, default ${XDG_CACHE_HOME:-~/.cache}/kolt-frontend-antlr) when
# missing.
#
# Usage:
#   regenerate-parser.sh          regenerate ../Generated/ in place
#   regenerate-parser.sh --check  regenerate into a temp dir and compare with
#                                 the committed files (exit 1 on drift)
set -euo pipefail

COMPONENT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
GRAMMAR_DIR="$COMPONENT_ROOT/Grammar"
GEN_DIR="$COMPONENT_ROOT/Generated"
PACKAGE="Kolt.Frontend.Grammar"

ANTLR_VERSION="4.13.2"
ANTLR_JAR_URL="https://www.antlr.org/download/antlr-${ANTLR_VERSION}-complete.jar"
ANTLR_JAR_SHA256="eae2dfa119a64327444672aff63e9ec35a20180dc5b8090b7a6ab85125df4d76"
CACHE_DIR="${ANTLR_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/kolt-frontend-antlr}"
ANTLR_JAR="$CACHE_DIR/antlr-${ANTLR_VERSION}-complete.jar"
JAVA_BIN="${JAVA_BIN:-java}"
GENERATED_FILES=(KotlinLexer.cs KotlinParser.cs KotlinParserBaseVisitor.cs KotlinParserVisitor.cs)

CHECK=0
case "${1:-}" in
	"") ;;
	--check) CHECK=1 ;;
	*)
		echo "usage: regenerate-parser.sh [--check]" >&2
		exit 2
		;;
esac

command -v "$JAVA_BIN" >/dev/null 2>&1 || {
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
OUT="$WORK/generated"
mkdir -p "$OUT"

# Lexer first: the parser needs the lexer's .tokens file (-lib).
"$JAVA_BIN" -jar "$ANTLR_JAR" -Dlanguage=CSharp -visitor -no-listener \
	-package "$PACKAGE" -o "$OUT" "$GRAMMAR_DIR/KotlinLexer.g4"
"$JAVA_BIN" -jar "$ANTLR_JAR" -Dlanguage=CSharp -visitor -no-listener \
	-package "$PACKAGE" -lib "$OUT" -o "$OUT" "$GRAMMAR_DIR/KotlinParser.g4"

if [[ "$CHECK" -eq 1 ]]; then
	status=0
	for f in "${GENERATED_FILES[@]}"; do
		if ! cmp -s "$OUT/$f" "$GEN_DIR/$f"; then
			echo "regenerate-parser.sh: committed file differs from regenerated output: $GEN_DIR/$f" >&2
			status=1
		fi
	done
	if [[ "$status" -eq 0 ]]; then
		echo "regenerate-parser.sh: committed generated sources match the pinned grammar/tool" >&2
	fi
	exit "$status"
fi

mkdir -p "$GEN_DIR"
for f in "${GENERATED_FILES[@]}"; do
	cp "$OUT/$f" "$GEN_DIR/$f"
done
echo "regenerated $GEN_DIR (package $PACKAGE)" >&2
