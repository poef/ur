# Ur in parallel

From the repository root, build a standalone HTML file with Python 3, lxml and Pandoc.

```sh
python3 reader/parallel/build.py
python3 reader/parallel/build.py --latin
```

The first command writes `www/parallel/index.html`. The second writes `www/la/index.html` with only the chapters available in Latin. Either accepts an optional output file. Both work offline. Neither command changes the public menu.

## Reading

Choose the languages on the cover or above the text. Choose Off in the second menu to read one column. The swap button changes sides. On a narrow screen, tap a paragraph or press Enter on it to reveal the corresponding passage. The contents menu opens any chapter. Where local storage is available, Continue returns to the last passage in this browser.

For example, append `?first=de&second=es#book-eight-ruth` to open Ruth in German and Spanish. Chapter links use the regular reader IDs. The full edition also supports `#sussex` and `#workshop`.

The primary language controls the second eyepiece and the illustrations. The wheel reveals the two readings together. A saved Sussex light travels in a copy of the complete parallel edition.

## Sources and checks

The builder reads the five illustrated HTML editions in `www`. Rebuild any changed individual editions first with `python3 reader/build.py LANG`. It reuses the order, pictures, scenes and paragraph breaks of those editions. The three Dutch afterwords come from the Dutch manuscripts when absent from the Dutch HTML. Kit’s and Auke’s Dutch texts were brought over from `340d0cd`.

Each chapter is a sequence of paragraphs, quotations, scene breaks, illustrations and interactive passages. A mismatched sequence stops the build. Paragraph order within a run of ordinary prose still needs editorial review after splits or joins. The English export turns Alice’s initial into an empty ordered list. Here that initial reads *A.* as in the manuscript.

Latin comes from `Translations/la`. The current two chapters have no illustrated prose replacements or embedded scenes. For later chapters, check the placement of the Widow, plate anchors and scene markers before enabling them.

Run `python3 reader/parallel/check.py` after both builds with Playwright and Chromium installed. An optional `CHROMIUM` environment variable selects a local browser executable.
