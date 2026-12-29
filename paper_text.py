"""Repair text that was copied from a PDF: wrong line breaks, extra spaces and split words.

python paper_text.py paper.txt -o clean.txt
"""

import argparse
import re
import sys
from pathlib import Path

LIGATURES = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
}
INVISIBLE = ("\u200b", "\u2060", "\ufeff")
CHARACTERS = str.maketrans({**LIGATURES, **dict.fromkeys(INVISIBLE, "")})

LINE_BREAK = r"[^\S\n]*\n[^\S\n]*"
SOFT_HYPHEN = re.compile(rf"\u00ad(?:{LINE_BREAK})?")
SPLIT_WORD = re.compile(rf"(?<=\w)-{LINE_BREAK}(?=(\w))")
PARAGRAPH_BREAK = re.compile(r"\n\s*\n")


def clean_text(text: str, *, keep_hyphens: bool = False, one_line: bool = False) -> str:
    """Return the text with one line per paragraph and single spaces.

    A word that was split at the end of a line is joined again. ``keep_hyphens`` keeps the hyphen,
    for texts where most of these words are compounds such as "well-known".
    """
    text = SOFT_HYPHEN.sub("", text.translate(CHARACTERS).replace("\r\n", "\n"))

    def join(match: re.Match[str]) -> str:
        # An uppercase letter or a digit means a real hyphen, as in "Anglo-Saxon" or "10-12".
        return "" if match[1].islower() and not keep_hyphens else "-"

    text = SPLIT_WORD.sub(join, text)
    paragraphs = (" ".join(paragraph.split()) for paragraph in PARAGRAPH_BREAK.split(text))
    return (" " if one_line else "\n\n").join(filter(None, paragraphs))


def parse_arguments(arguments: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Repair text that was copied from a PDF.")
    parser.add_argument("file", nargs="?", type=Path, help="text file; standard input if left out")
    parser.add_argument("-o", "--output", type=Path, help="write here instead of the screen")
    parser.add_argument(
        "--keep-hyphens", action="store_true", help="keep the hyphen of words split over two lines"
    )
    parser.add_argument("--one-line", action="store_true", help="join the paragraphs too")
    return parser.parse_args(arguments)


def main() -> None:
    arguments = parse_arguments()
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        text = arguments.file.read_text(encoding="utf-8") if arguments.file else sys.stdin.read()
        cleaned = clean_text(text, keep_hyphens=arguments.keep_hyphens, one_line=arguments.one_line)
        if arguments.output:
            arguments.output.write_text(cleaned + "\n", encoding="utf-8")
        else:
            print(cleaned)
    except (OSError, UnicodeDecodeError) as error:
        raise SystemExit(f"Cannot process the text: {error}") from error


if __name__ == "__main__":
    main()
