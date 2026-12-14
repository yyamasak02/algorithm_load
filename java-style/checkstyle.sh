#!/usr/bin/env bash
# 使い方:
#   java-style/checkstyle.sh <Main.java> [...]   指定した Java ファイルを Checkstyle で検査
# pre-commit からはコミット対象の Java ファイルが渡される。
# Checkstyle 本体は初回だけダウンロードし、~/.cache/checkstyle に保存する。
set -euo pipefail

# VERSION は .vscode/settings.json の java.checkstyle.version と揃える
VERSION="9.3"
SHA256="02ad3307e46059a7c4f8af6c5f61f477bc5fd910e56afb145c45904c95d213ac"

if [[ $# -eq 0 ]]; then
  echo "[ERROR] 検査する Java ファイルを指定してください" >&2
  exit 1
fi

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/checkstyle"
JAR="$CACHE/checkstyle-$VERSION-all.jar"

if [[ ! -f "$JAR" ]]; then
  mkdir -p "$CACHE"
  tmp="$(mktemp "$CACHE/download.XXXXXX")"
  trap 'rm -f "$tmp"' EXIT
  curl -fsSL --retry 5 --retry-all-errors -o "$tmp" \
    "https://github.com/checkstyle/checkstyle/releases/download/checkstyle-$VERSION/checkstyle-$VERSION-all.jar"
  echo "$SHA256  $tmp" | sha256sum --check --quiet
  mv "$tmp" "$JAR"
fi

java -jar "$JAR" -c "$DIR/checkstyle.xml" "$@"
