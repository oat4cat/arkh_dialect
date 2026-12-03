# -*- coding: utf-8 -*-
"""Фильтрует строки semantic_benchmark_labels.txt и форматирует их для JSON."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "utils" / "semantic_benchmark_labels.txt"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Выводит строки файла, содержащие указанное слово, "
            "в формате элементов JSON-массива."
        )
    )
    parser.add_argument(
        "-w",
        "--word",
        required=True,
        help="слово или текст для поиска без учёта регистра",
    )
    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        default=DEFAULT_INPUT,
        help=f"путь к исходному файлу (по умолчанию: {DEFAULT_INPUT})",
    )
    return parser.parse_args()


def matching_lines(path: Path, word: str) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(f"Файл не найден: {path}")

    needle = word.casefold()
    with path.open("r", encoding="utf-8-sig") as source:
        return [
            line
            for raw_line in source
            if (line := raw_line.strip()) and needle in line.casefold()
        ]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()

    try:
        lines = matching_lines(args.file, args.word)
    except (OSError, UnicodeError) as error:
        raise SystemExit(str(error)) from error

    print(",\n".join(json.dumps(line, ensure_ascii=False) for line in lines))


if __name__ == "__main__":
    main()
