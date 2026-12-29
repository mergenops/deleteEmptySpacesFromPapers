# Clean up text copied from papers

Text copied from a PDF is full of wrong line breaks, extra spaces and split words. This small program
repairs it. It needs only Python 3.11 or newer.

```sh
python paper_text.py example.txt
python paper_text.py paper.txt -o clean.txt
```

Without a file it reads standard input, so the clipboard works too. In PowerShell:

```powershell
$OutputEncoding = [Text.UTF8Encoding]::new()
Get-Clipboard | python paper_text.py
```

| Before | After |
|---|---|
| line breaks inside a paragraph, double spaces | single spaces |
| `evolu-` / `tion` on two lines | `evolution` |
| `Anglo-` / `Saxon` on two lines | `Anglo-Saxon` |
| joined letters such as `ﬁ` and `ﬂ` | `fi` and `fl` |
| invisible characters | removed |
| empty lines between paragraphs | kept |

| Option | Effect |
|---|---|
| `-o FILE` | Writes to a file |
| `--keep-hyphens` | Keeps the hyphen of words split over two lines |
| `--one-line` | Joins the paragraphs too |

The program cannot know whether a hyphen at the end of a line belongs to the word. `well-` / `known`
becomes `wellknown`; use `--keep-hyphens` for texts with many such words.

From Python: `from paper_text import clean_text`.

## Tests

```sh
pip install -r requirements-dev.txt
pytest
```

## License

[MIT](LICENSE). The text in `example.txt` is from Charles Darwin, *On the Origin of Species* (1859),
which is in the public domain.
