import argparse
import os
import subprocess
import sys
import time

import yaml

ABC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def init_config(path: str = "config.yml") -> dict:
    with open(path, "r") as f:
        config = yaml.safe_load(f)
    return {
        "default_folders": config.get("default_folders", []),
        "timeout": config.get("timeout", 3),
    }


def get_files(folder: str) -> list[str]:
    files = []
    for root, _, filenames in os.walk(f"{folder}/tests"):
        for filename in filenames:
            if filename.endswith(".txt"):
                files.append(os.path.join(root, filename))
    return sorted(files)


SOURCE_FILES: dict[str, str] = {
    "python": "main.py",
    "java": "Main.java",
    "rust": "main.rs",
    "kotlin": "Main.kt",
}


def detect_language(folder: str) -> str | None:
    for language, filename in SOURCE_FILES.items():
        if os.path.exists(f"{folder}/{filename}"):
            return language
    return None


def build(folder: str, language: str) -> list[str] | None:
    """コンパイルが必要な言語は一度だけビルドし、実行コマンドを返す。失敗時は None。"""
    src = f"{folder}/{SOURCE_FILES[language]}"
    if not os.path.exists(src):
        print(f"[ERROR] {src} not found")
        return None
    if language == "python":
        return [sys.executable, src]
    if language == "java":
        out_dir = f"{folder}/.java_build"
        os.makedirs(out_dir, exist_ok=True)
        result = subprocess.run(["javac", "-encoding", "UTF-8", "-d", out_dir, src])
        if result.returncode != 0:
            print("[ERROR] javac failed")
            return None
        return ["java", "-Xss512m", "-cp", out_dir, "Main"]
    if language == "rust":
        binary = f"{folder}/rust_main"
        result = subprocess.run(["rustc", "-O", src, "-o", binary])
        if result.returncode != 0:
            print("[ERROR] rustc failed")
            return None
        return [binary]
    if language == "kotlin":
        # Kotlin 標準ライブラリを同梱した実行可能 jar を作り、java で起動する
        out_dir = f"{folder}/.kotlin_build"
        os.makedirs(out_dir, exist_ok=True)
        jar = f"{out_dir}/Main.jar"
        result = subprocess.run(
            ["kotlinc", src, "-include-runtime", "-nowarn", "-d", jar]
        )
        if result.returncode != 0:
            print("[ERROR] kotlinc failed")
            return None
        return ["java", "-Xss512m", "-jar", jar]
    return None


def run_tests(files: list[str], folder: str, timeout: int, language: str) -> None:
    cmd = build(folder, language)
    if cmd is None:
        return
    for file in files:
        print(f"Running test: {file}")
        try:
            with open(file, "r") as f:
                start = time.perf_counter()
                subprocess.run(cmd, stdin=f)
                end = time.perf_counter()
            print()
            print(f"Execution time: {(end - start) * 1000:.2f} ms")
        except Exception as e:
            print(f"Error running test: {e}")
        print("-----------------------------------\n")


def main():
    # 子プロセスの出力と順序が入れ替わらないよう行単位でフラッシュする
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-p",
        "--pro",
        type=str,
        default=None,
        help=(
            "python/java/rust/kotlin "
            "(省略時: main.py があれば python, なければ自動判定)"
        ),
    )
    parser.add_argument("-d", "--dir", type=str, default=None)
    parser.add_argument("-t", "--target", type=str, default=None)
    args = parser.parse_args()
    if args.dir is None:
        print("[ERROR] --dir is required")
        return
    # 相対パスはカレントディレクトリ→ABCディレクトリの順で解決する
    if not os.path.isabs(args.dir) and not os.path.isdir(args.dir):
        args.dir = os.path.join(ABC_DIR, args.dir)
    args.dir = os.path.abspath(args.dir)
    target_dir = f"{args.dir}/{args.target}"
    if args.pro is not None and args.pro not in SOURCE_FILES:
        print(f"[ERROR] not support {args.pro}")
        return
    config = init_config(f"{args.dir}/config.yml")
    if args.target is None or not os.path.exists(target_dir):
        print(f"[INFO] running default folders: {config['default_folders']}")
        folders = [f"{args.dir}/{file}" for file in config["default_folders"]]
    else:
        folders = [target_dir]
    for folder in folders:
        files = get_files(folder=folder)
        language = args.pro or detect_language(folder)
        if language is None:
            print(f"[ERROR] no source file in {folder}")
            continue
        print(f"[INFO] Running {folder} Problems ({language})")
        run_tests(
            files=files, folder=folder, timeout=config["timeout"], language=language
        )


if __name__ == "__main__":
    main()
