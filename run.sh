#!/usr/bin/env bash
# 使い方:
#   ./run.sh 447            contest_447 の default_folders を全部実行
#   ./run.sh 447 d          contest_447 の d を実行
#   ./run.sh 447 d -p java  言語指定 (python/java/rust/kotlin)
#   ./run.sh 447 d -j       Java で実行 (-p java と同じ。--java も可)
#   ./run.sh 447 -j         contest_447 の default_folders を Java で実行
#   ./run.sh 447 d -k       Kotlin で実行 (-p kotlin と同じ。--kotlin も可)
#   ./run.sh -h             このヘルプを表示 (引数なしでも表示)
# 言語を省略した場合: main.py があれば python、なければ Main.java → main.rs → Main.kt の順で自動判定
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ABC="$ROOT/atcoder/ABC"
cd "$ROOT"

usage() {
  sed -n '2,/^set -/{/^set -/!s/^# \{0,1\}//p}' "${BASH_SOURCE[0]}"
}

if [[ $# -eq 0 || "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

contest=""
problem=""
lang=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    -j|--java) lang=(-p java); shift ;;
    -k|--kotlin) lang=(-p kotlin); shift ;;
    -p|--pro)
      [[ $# -ge 2 ]] || { echo "[ERROR] $1 には言語名が必要です" >&2; exit 1; }
      lang=(-p "$2"); shift 2 ;;
    -*) echo "[ERROR] 不明なオプション: $1" >&2; usage >&2; exit 1 ;;
    *)
      if [[ -z "$contest" ]]; then contest="$1"
      elif [[ -z "$problem" ]]; then problem="$1"
      else echo "[ERROR] 引数が多すぎます: $1" >&2; exit 1
      fi
      shift ;;
  esac
done

[[ -n "$contest" ]] || { echo "[ERROR] コンテスト番号を指定してください" >&2; exit 1; }

args=(-d "$ABC/contest_${contest#contest_}")
[[ -n "$problem" ]] && args+=(-t "$problem")

exec uv run python "$ABC/scripts/run.py" "${args[@]}" "${lang[@]}"
