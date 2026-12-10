# Anag-translation

Community project with the goal of translating Urza's *Anarchoagorismus* into English.

In the book's afterword the author writes: „na knihu si nenárokuji žádná autorská práva, nakládejte s ní, jak je libo“ (I claim no copyright on the book; do with it as you like).

## Layout

| Path | Contents |
|---|---|
| `cs/anag.pdf` | The published original |
| `cs/*.md` | Czech source text, one file per chapter. Translate from these. |
| `en/*.md` | English translation, same file names as in `cs/` |
| `GLOSSARY.md` | Agreed terms |
| `STYLE.md` | Style rules |
| `CONTRIBUTING.md` | How to translate and review |

## Status

Progress is tracked in [the issues](https://github.com/nexu-21/Anag-translation/issues), one per file:

- open, unclaimed: free to take
- claimed in a comment: being translated
- pull request open: in review
- closed: reviewed and merged

## Building

Needs [Pandoc](https://pandoc.org) 3 or newer, plus [Typst](https://typst.app) for the PDF.

```sh
make epub   # build/anarchoagorism.epub
make pdf    # build/anarchoagorism.pdf
make web    # build/web/
make check  # compare the structure of en/ with cs/
```
