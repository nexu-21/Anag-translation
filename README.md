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

Statuses: `todo`, `draft`, `reviewed`, `final`.

| File | Status | Translator | Reviewer |
|---|---|---|---|
| 00a-obalka | todo | | |
| 00b-venovani-a-podekovani | todo | | |
| 00c-predmluva | todo | | |
| 01-svoboda | todo | | |
| 02-skolstvi | todo | | |
| 03-indoktrinace | todo | | |
| 04-poslusnost | todo | | |
| 05-adultismus | todo | | |
| 06-vedeni | todo | | |
| 07-autorita | todo | | |
| 08-stat | todo | | |
| 09-demokracie | todo | | |
| 10-etatismus | todo | | |
| 11-zlocin | todo | | |
| 12-anarchie | todo | | |
| 13-revoluce | todo | | |
| 14-politika | todo | | |
| 15-osvobozeni | todo | | |
| 16-neposlusnost | todo | | |
| 17-seberozvoj | todo | | |
| 18-sdileni | todo | | |
| 19-praxe | todo | | |
| 20-participace | todo | | |
| 21-budoucnost | todo | | |
| 22-laska | todo | | |
| 23-doslov | todo | | |
| 24-amen | todo | | |
| 25-podporovatele | decide | | |
| 26-zaver | decide | | |

`decide`: not yet agreed whether it belongs in the English edition. `25-podporovatele` holds supporters' own texts and ads, which the author's statement may not cover. `26-zaver` ends with the Czech edition's colophon and ISBNs.

## Building

Needs [Pandoc](https://pandoc.org) 3 or newer, plus [Typst](https://typst.app) for the PDF.

```sh
make epub   # build/anarchoagorism.epub
make pdf    # build/anarchoagorism.pdf
make web    # build/web/
make check  # compare the structure of en/ with cs/
```
