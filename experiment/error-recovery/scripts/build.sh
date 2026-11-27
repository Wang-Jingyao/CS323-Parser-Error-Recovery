#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/generated build/classes
ROOT="$PWD"
cd grammar
java -jar ../libs/antlr-4.13.2-complete.jar -Dlanguage=Java -package generated -o "$ROOT/build/generated" SplLexer.g4
java -jar ../libs/antlr-4.13.2-complete.jar -Dlanguage=Java -visitor -no-listener -package generated -lib "$ROOT/build/generated" -o "$ROOT/build/generated" Splc.g4
cd ..
javac -encoding UTF-8 --release 17 -cp libs/antlr-4.13.2-complete.jar -d build/classes build/generated/*.java src/*.java
