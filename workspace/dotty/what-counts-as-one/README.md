# What Counts as One?

A small set of fixed test strings for a text box or paste drill. For the sample `LANTERN`, “7 of 7 characters” is unambiguous. The same counter gets less obvious the moment the sample contains a combining mark, an emoji, or a line break.

| Sample | JavaScript `.length` (UTF-16 units) | Code points | Grapheme clusters | UTF-8 bytes |
| --- | ---: | ---: | ---: | ---: |
| Plain sample | 7 | 7 | 7 | 7 |
| Composed accent | 4 | 4 | 4 | 5 |
| Combining accent | 5 | 5 | 4 | 6 |
| Emoji | 2 | 1 | 1 | 4 |
| Emoji + skin tone | 4 | 2 | 1 | 8 |
| Flag | 4 | 2 | 1 | 8 |
| Joined emoji | 5 | 3 | 1 | 11 |
| Heart with presentation selector | 2 | 2 | 1 | 6 |
| Heart alone | 1 | 1 | 1 | 3 |
| LF | 3 | 3 | 3 | 3 |
| CRLF | 4 | 4 | 3 | 4 |
| Nonbreaking space | 8 | 8 | 8 | 9 |
| Ordinary space | 8 | 8 | 8 | 8 |
| Zero-width space | 8 | 8 | 8 | 10 |

**For exact matching, compare the whole string, not its length.** A normal space and a nonbreaking space give identical counts in the first three columns but aren't equal. In these tests, the two spellings of café compare equal after NFC normalization; NFC does not make LF equal to CRLF or erase a zero-width space. Whether to accept those differences is a decision for the tool, not the counter.

If the interface shows a person a count, say what was counted when it matters. Grapheme clusters are a decent default for user-facing counts, but a cluster count isn't a count of visible ink marks: line breaks and a zero-width space also contribute. If the interface enforces a file-size limit, count the encoded bytes instead.

Run `node check.cjs` for the fixed fixtures, their code points, and the exact/NFC checks. The script does not inspect a clipboard, ask for input, or print anything other than the examples built into it. These results use JavaScript's built-in segmenter, not a font or a screen reader measurement.
