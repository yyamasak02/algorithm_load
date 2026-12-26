#!/usr/bin/env python3
"""Claude Code の PreToolUse フック。

リポジトリ外への書き込みを、実行前にユーザーの承認制にする。

このリポジトリの中のファイルは自由に編集してよい。リポジトリの外にあるファイル
(ホームディレクトリの設定など) への書き込みは、
ほかのプロジェクトや環境に影響しうるため、
実行前に必ずユーザーへ確認を出す (permissionDecision: "ask")。

対象:
  - Write / Edit / NotebookEdit: 書き込み先のパスを判定する。
  - Bash: ファイルを変更するコマンド (rm, mv, cp, mkdir, chmod, ln, tee, sed -i など) と
    リダイレクト (>, >>) の書き込み先を推定して判定する。シェルの解析は簡易的なので、
    すべての書き込みを検出できるわけではない。

例外 (確認なしで書いてよいリポジトリ外のパス):
  - Claude Code のセッション用一時ディレクトリ (/tmp/claude-<uid>/)
  - このプロジェクトの Claude Code メモリディレクトリ
  - /dev/null などの特殊ファイル
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys

REPO_ROOT = os.path.realpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
HOME = os.path.expanduser("~")

ALLOWED_OUTSIDE_PREFIXES = [
    f"/tmp/claude-{os.getuid()}/",
    os.path.join(
        HOME,
        ".claude",
        "projects",
        REPO_ROOT.replace("/", "-").replace("_", "-"),
        "memory",
    )
    + "/",
]
ALLOWED_OUTSIDE_EXACT = {"/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty"}

# ファイルを作成・変更・削除するコマンド。値は「書き込み先とみなす引数」の扱い。
#   "all": オプション以外のすべての引数
#   "last": 最後の引数 (cp, mv, ln, install のコピー先)
WRITE_COMMANDS = {
    "rm": "all",
    "rmdir": "all",
    "unlink": "all",
    "mkdir": "all",
    "touch": "all",
    "truncate": "all",
    "shred": "all",
    "tee": "all",
    "chmod": "all",
    "chown": "all",
    "chgrp": "all",
    "mv": "all",
    "cp": "last",
    "ln": "last",
    "install": "last",
    "rsync": "last",
}

SEPARATORS = {"&&", "||", ";", ";;", "|", "|&", "&", "(", ")", "{", "}", "!"}
# 次のトークンが書き込み先になるリダイレクト
WRITE_REDIRECTS = {">", ">>", ">|", "&>", "&>>", "<>"}
# 次のトークンがファイルディスクリプタ (2>&1 など) で、書き込み先ではないリダイレクト
FD_REDIRECTS = {">&", "<&", "<", "<<", "<<<"}


def resolve(path: str, cwd: str) -> str:
    """~ と環境変数を展開し、cwd を基準にした実パスにする。"""
    expanded = os.path.expandvars(os.path.expanduser(path))
    return os.path.realpath(os.path.join(cwd, expanded))


def is_allowed(path: str, cwd: str) -> bool:
    """path がリポジトリ内、または例外として許可された場所なら True。"""
    resolved = resolve(path, cwd)
    if resolved in ALLOWED_OUTSIDE_EXACT:
        return True
    if resolved == REPO_ROOT or resolved.startswith(REPO_ROOT + "/"):
        return True
    return any(
        (resolved + "/").startswith(prefix) for prefix in ALLOWED_OUTSIDE_PREFIXES
    )


def split_commands(tokens: list[str]) -> list[list[str]]:
    """トークン列を && ; | などの区切りで個々のコマンドに分ける。"""
    commands: list[list[str]] = [[]]
    for token in tokens:
        if token in SEPARATORS:
            commands.append([])
        else:
            commands[-1].append(token)
    return [c for c in commands if c]


def bash_write_targets(command: str, cwd: str) -> list[str]:
    """Bash コマンドから書き込み先と思われるパスを集める。

    コマンド中の cd を追跡し、相対パスは
    cd 後のディレクトリを基準にした絶対パスにして返す。
    """
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()<>")
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        # クォートが閉じていないなど解析できない場合は、そのまま実行させる (判定不能)。
        return []

    targets: list[str] = []
    for cmd in split_commands(tokens):
        before = len(targets)
        args: list[str] = []
        i = 0
        while i < len(cmd):
            token = cmd[i]
            if token in WRITE_REDIRECTS:
                if i + 1 < len(cmd):
                    targets.append(cmd[i + 1])
                i += 2
                continue
            if token in FD_REDIRECTS:
                i += 2
                continue
            args.append(token)
            i += 1

        # 先頭の環境変数代入 (FOO=bar cmd) と sudo / command などの前置きを飛ばす。
        while args and (
            re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", args[0])
            or args[0] in {"sudo", "command", "env", "nohup", "time"}
        ):
            args.pop(0)
        if not args:
            targets[before:] = [resolve(t, cwd) for t in targets[before:]]
            continue

        name = os.path.basename(args[0])
        rest = args[1:]
        operands = [a for a in rest if not a.startswith("-")]

        if name in {"cd", "pushd"}:
            cwd = resolve(operands[0] if operands else HOME, cwd)
        elif name == "sed" and any(
            a == "-i" or a.startswith("-i") or a.startswith("--in-place") for a in rest
        ):
            # sed -i の最初の非オプション引数はスクリプトなので除く。
            # -e 指定がある場合は、非オプション引数がすべてファイル。
            files = operands if "-e" in rest else operands[1:]
            targets.extend(files)
        elif name == "dd":
            targets.extend(a[3:] for a in rest if a.startswith("of="))
        elif name in WRITE_COMMANDS and operands:
            if WRITE_COMMANDS[name] == "last":
                targets.append(operands[-1])
            elif name in {"chmod", "chown", "chgrp"}:
                targets.extend(operands[1:])  # 最初はモード / 所有者
            else:
                targets.extend(operands)
        targets[before:] = [resolve(t, cwd) for t in targets[before:]]
    return targets


def ask(reason: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": reason,
                }
            },
            ensure_ascii=False,
        )
    )


def main() -> None:
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input") or {}
    cwd = data.get("cwd") or os.getcwd()

    if tool in {"Write", "Edit", "NotebookEdit"}:
        path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        if path and not is_allowed(path, cwd):
            ask(
                f"リポジトリ外のファイルへの書き込みです: {path}\n"
                "リポジトリ外の変更はユーザーの承認が必要です。"
            )
        return

    if tool == "Bash":
        outside = [
            t
            for t in bash_write_targets(tool_input.get("command", ""), cwd)
            if not is_allowed(t, cwd)
        ]
        if outside:
            ask(
                "リポジトリ外のパスを変更する可能性があるコマンドです: "
                + ", ".join(outside)
                + "\nリポジトリ外の変更はユーザーの承認が必要です。"
            )


if __name__ == "__main__":
    main()
