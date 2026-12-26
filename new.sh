#!/usr/bin/env bash
# 使い方:
#   ./new.sh 487    contest_487 がなければ contest_template からコピーして作成
#                   すでにあれば retry.py を実行 (各問題の main.* を old/N/ に退避し、template の main.* に戻す)
#   ./new.sh -h     このヘルプを表示 (引数なしでも表示)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ABC="$ROOT/atcoder/ABC"
TEMPLATE="$ABC/contest_template"
cd "$ROOT"

usage() {
  sed -n '2,/^set -/{/^set -/!s/^# \{0,1\}//p}' "${BASH_SOURCE[0]}"
}

if [[ $# -eq 0 || "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi
if [[ $# -gt 1 ]]; then
  echo "[ERROR] 引数が多すぎます" >&2
  usage >&2
  exit 1
fi

contest="${1#contest_}"
if [[ -z "$contest" || "$contest" == */* || "$contest" == template ]]; then
  echo "[ERROR] 不正なコンテスト名: $1" >&2
  exit 1
fi
dst="$ABC/contest_$contest"

if [[ -e "$dst" ]]; then
  echo "[INFO] $dst は既に存在するため retry を実行します"
  uv run python "$ABC/scripts/retry.py" -t "$contest"
  echo "[INFO] 退避先: $dst/<問題>/old/"
else
  cp -r "$TEMPLATE" "$dst"
  # template 側で生成されたキャッシュやビルド成果物は持ち込まない
  find "$dst" \( -name __pycache__ -o -name .java_build -o -name .kotlin_build -o -name rust_main -o -name old \) -prune -exec rm -rf {} +
  echo "[INFO] 作成しました: $dst"
fi
