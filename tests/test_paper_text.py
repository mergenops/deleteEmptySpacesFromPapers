import subprocess
import sys
from pathlib import Path

import pytest

from paper_text import clean_text

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    ("broken", "expected"),
    [
        ("There  is\tgrandeur \n in this view", "There is grandeur in this view"),
        ("first line\r\nsecond line\r\n", "first line second line"),
        ("one\n\n two\nthree \n \n\n four", "one\n\ntwo three\n\nfour"),
        ("a beautiful evolu-\ntion", "a beautiful evolution"),
        ("a beautiful evolu- \n  tion", "a beautiful evolution"),
        ("evolu\u00ad\ntion and evo\u00adlution", "evolution and evolution"),
        ("the Anglo-\nSaxon time", "the Anglo-Saxon time"),
        ("pages 10-\n12", "pages 10-12"),
        ("a well-known fact", "a well-known fact"),
        ("yaşam gücü-\nnün kökeni", "yaşam gücünün kökeni"),
        ("de\ufb01ne the \ufb02ow", "define the flow"),
        ("zero\u200bwidth and\u00a0fixed space", "zerowidth and fixed space"),
        ("end-\n\nNew paragraph", "end-\n\nNew paragraph"),
        ("  \n \n ", ""),
    ],
)
def test_clean_text(broken: str, expected: str) -> None:
    assert clean_text(broken) == expected


def test_clean_text_does_not_change_clean_text() -> None:
    cleaned = clean_text((ROOT / "example.txt").read_text(encoding="utf-8"))
    assert "\n" not in cleaned
    assert clean_text(cleaned) == cleaned


def test_options() -> None:
    assert clean_text("a well-\nknown fact", keep_hyphens=True) == "a well-known fact"
    assert clean_text("one\n\ntwo", one_line=True) == "one two"


def run(*arguments: str, text: str = "") -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(ROOT / "paper_text.py"), *arguments]
    return subprocess.run(command, input=text, capture_output=True, encoding="utf-8", timeout=30)


def test_command_line(tmp_path: Path) -> None:
    source, target = tmp_path / "makale.txt", tmp_path / "temiz.txt"
    source.write_text("doğal  seçi-\nlim", encoding="utf-8")
    assert run(str(source), "-o", str(target)).returncode == 0
    assert target.read_text(encoding="utf-8") == "doğal seçilim\n"
    assert run(text="doğal \n seçilim").stdout == "doğal seçilim\n"


def test_missing_file_is_explained(tmp_path: Path) -> None:
    result = run(str(tmp_path / "yok.txt"))
    assert result.returncode == 1
    assert "Cannot process the text" in result.stderr
    assert "Traceback" not in result.stderr
