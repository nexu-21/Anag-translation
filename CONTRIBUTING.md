# Contributing

1. **Claim a file.** Pick an unclaimed [issue](https://github.com/nexu-21/Anag-translation/issues) and leave a comment, so nobody duplicates your work.
2. **Read** `STYLE.md` and `GLOSSARY.md`.
3. **Translate** `cs/NN-name.md` into `en/NN-name.md`. Keep the same headings, paragraphs and list items, in the same order.
4. **Run** `make check`.
5. **Open a pull request**, one file per pull request, with `Closes #N` (the issue number) in its description.
6. **Review.** Someone other than the translator compares it with the Czech paragraph by paragraph. Merge only after that; merging closes the issue.

## AI drafts

AI drafting is welcome. The person who submits a draft is responsible for it: read it against the Czech first, and say in the pull request which tool you used. The reviewer must be a human who reads Czech.

Watch for dropped or merged sentences, softened claims, invented wording in quotations, and inconsistent terms.

## Fixing the Czech source

If `cs/*.md` differs from the PDF, fix the Markdown in its own pull request and update the English file if needed. Don't "improve" the author's text.
