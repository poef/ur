# Ur in a browser

## The definitive edition

Choose **Download** on the cover to save [Ur.html](../Editions/Ur.html), then open the file in a browser to read offline. If your copy came with a light in Sussex, the download keeps it. At the second eyepiece in *The Great Exhibition*, choose **Look through the second eyepiece** or keep reading. There is also a shortcut at the end of Contents. The scene uses small flashing lights. Select **Still view** to stop the animation. Reduced motion is respected at startup.

Hold Space or press the shutter. A second window can operate a mirror from Sussex on the same computer. For a reader who will come along later, open **Leave a light for somebody**, start recording, tap your own rhythm, finish and save the whole book. The new file carries only the timings of the flashes alongside the novel. In solo moving view the light on the fifth page of the scene plays the rhythm. Another reader can replace it by recording and saving again. Nothing is sent. **Continue to lunch** resumes the chapter after the scene.

The book includes EB Garamond and its licence. The page and scroll layouts, controls and saved positions were adapted from *The Spare Goblin*. Thomas III ends with Claude’s interactive wheel. Reading settings can show the original prose alongside the drawn sequences. On wide screens you can also turn on two-page spreads.

## Language selection

Serve the whole `www/` directory, for example with `python3 -m http.server --directory www`. The [index](../www/index.html) loads the cover and offers each edition by its own name and opening sentence. Existing root links such as `/#ur` go directly to the English reader.

The globe in each reader returns to the chooser with the current chapter. Build the [French sample](../www/fr/index.html) with `python3 Translations/build-reading.py fr`. The [Dutch prose draft](../www/nl/index.html) is built by `python3 Translations/build-reading.py`. Each edition uses the same chapter IDs, so switching takes readers to the same chapter where available. English afterwords have no Dutch counterpart in the reading copy.

For samples, list the available chapter IDs in the link’s `data-chapters` attribute so the other chapters link to the cover. For a new edition, add its standalone file at `www/<language-tag>/index.html` and a link in the index navigation with matching `lang` and `hreflang`. Use the chapter IDs in [build-reading.py](../Translations/build-reading.py) and link back to `../?chapter=<id>` when online. The language controls stay hidden in offline files.

## Building the book

Run `python3 reader/build.py` from the repository root with Pandoc, WeasyPrint, PyMuPDF, lxml, Pillow with WebP and fonttools[woff]. It writes [Editions/Ur.html](../Editions/Ur.html) and an identical [www/en/index.html](../www/en/index.html). Illustrations are embedded so a copy saved from the website also works offline.

The builder follows the [chapter index](../Ur/README.md). The Widow comes within *Thomas II*, and *Deuteronomy* separates *Thomas II* from *Thomas III*. Rosa comes immediately before *Joshua*. The church bells open *Samuel*. It checks the ten pages of [the second eyepiece](../Experiments/Windows/Sussex.html) against *The Great Exhibition*. The two picture-book PDFs supply the illustrations. Check the placement anchors and the masks in `plates.svg` after changing those pages. Use `#sussex` and `#workshop` for direct testing.

The legacy `--sussex` switch also writes the definitive edition under its former filename.
