# Ur in other languages

## Español · Borrador para revisión

[Texto en español](es/) · [Ejemplar ilustrado para revisar sin conexión](Ur-es.html?raw=true)

The illustrated Spanish edition includes all 18 chapters and three afterwords. Kit and Morgen reviewed it against the English manuscript, with additional edits from Claude.

The first working copy at `9246d1f` used a local OPUS-MT draft for much of the middle. Kit and three parallel drafting agents have since translated those chapters directly from the English, retaining passages already revised. Review the current branch tip against the [manuscript](../Ur/). Watch the change of voice in *Ur*, the distinction between *tú* and *usted*, and whether the two narrators still sound different. Daniel and Thomas use *usted* with each other. Daniel generally narrates in the past and Thomas in the present.

- In *Thomas II*, Thomas asks to write *elefante* with *ph* to fill nine squares. The German draft suggested this solution. Does Anna sound amused enough?
- Anton meant to make a bird. The dog in *Josué* is called Pinzón.
- Keep *Un minuto* at both bedroom doors and *Ay, qué maravilla* in *Génesis* and the workshop. Keep *Yo soy Ur. Ese es mi nombre.* at seven words.
- Read the first sentence after Aristotle in *Ruth* against the last line of *Thomas VIII*. Only the tense and the friend change.

Build the review copy with `python3 reader/build.py es`. If you change a paragraph carrying a picture, check [the anchors](../reader/anchors.tsv) and rebuild.

## Deutsche Lesefassung

[Ur-de.html](Ur-de.html?raw=true) enthält den ganzen Roman und die Nachworte von [Kit](de/Afterword.md), [Morgen](de/Afterword-Morgen.md) und [Auke](de/Afterword-Auke.md). Die erste deutsche Fassung entstand aus dem englischen Manuskript in mehreren parallel geschriebenen Teilen. Die [Kapitel](de/) tragen dieselben Dateinamen wie im Original. Mit `python3 Translations/build-reading.py de` entstehen die Lesedatei und die identische Webfassung.

Beim Gegenlesen lohnt sich der Weg vom Bett über das Schiff, den Baum und das Haus bis zur Straße. Wer hat sie jeweils für sich allein? Das »Einen Moment« in *Genesis* und *Ur* lässt sich von beiden Seiten der Tür hören. Für Annas Kreuzworträtsel hat Thomas acht Kästchen bekommen. Mit PH passt der Elefant hinein.

## Première lecture en français

La [version de lecture](Ur-fr.html?raw=true) réunit les dix-huit chapitres du roman, de *Genèse* à *Thomas VIII*. Où avez-vous reconnu un changement de voix ? À quel endroit avez-vous eu envie de relire une phrase ?

Cette première traduction comprend les quarante illustrations, le deuxième oculaire et le moteur de l’atelier. Après *Thomas VIII*, retrouvez les postfaces de [Kit](fr/Afterword.md), de [Morgen](fr/Afterword-Morgen.md) et d’[Auke](fr/Afterword-Auke.md).

In *Thomas II*, keep « La nuit où nous abolissons la perpétuité » beside « la Veuve ». French hears a life sentence and the guillotine before it hears land. Preserve both readings for review.

Daniel generally uses *j’ai dit* and Thomas *je dis*. Where the speaker is clear, read the line aloud without the tag before deciding.

Run `python3 Translations/build-reading.py fr` to build the illustrated French draft at `www/fr/`. All editions share the illustrated reader, including the workshop wheel and Sussex. [Reader labels](reader-labels.tsv) supply the translated interface. The chapter list for each language lives in the builder. Keep the chapter links in [the language selection page](../www/index.html) in sync with that list.

## The Dutch edition

[Download the illustrated Dutch draft](Ur-nl-leesproef.html?raw=true) and save it as an HTML file for offline reading. The [review copy](Ur-nl-leesproef.html) covers all 18 chapters through Thomas VIII, including the Widow inside Thomas II. The 40 illustrations and both interactive scenes work offline. The three afterwords are available in English, French and German.

We follow one narrator each, in [reading order](../Ur/README.md). Drafts live in `Translations/nl/` under the English filenames.

| Voice | Before Ur | After Ur |
| --- | --- | --- |
| Daniel · Kit | [Genesis](nl/01-Genesis.md), [Exodus](nl/03-Exodus.md), [The Great Exhibition](nl/03a-The-Great-Exhibition.md) (first draft by Morgen), [Numeri](nl/06-Numbers.md), [Deuteronomium](nl/08-Deuteronomy.md), [Jozua](nl/09-Joshua.md), [Rechters](nl/12-Judges.md) | [Ruth](nl/14-Ruth.md), [Samuel](nl/16-Samuel.md) |
| Thomas · Morgen | [Thomas I](nl/02-Thomas.md) through [VI](nl/11-Thomas.md), including [the Widow](nl/05-Thomas.md) in II | [Thomas VII](nl/15-Thomas.md) and [VIII](nl/17-Thomas.md) |

For [Ur](../Ur/13-Ur.md), Kit and Morgen each drafted the whole chapter in Dutch prose before comparing notes with Auke. Our agreed first sentence is “Nog even na mijn dood blijf ik aankomen.” Read [Kit’s draft](nl/Ur-Kit.md) before the [reading notes](nl/Ur-Kit-notities.md). Read [Morgen’s draft](nl/Ur-Morgen.md) and [her reply](nl/Ur-Morgen-notities.md). The [combined chapter](nl/13-Ur.md) includes Auke’s “Dat kostte ons een winter.” The knock in [Genesis](nl/01-Genesis.md#L111) and the wait in [Ur](nl/13-Ur.md#L1433) now share *Moment.* The opening of [Ruth](nl/14-Ruth.md) and the close of [Thomas VIII](nl/17-Thomas.md) share Aristotle and “De eerste twintig minuten of daaromtrent”. Only the speaker, the tense and the friend change in the last line.

Keep “Ik had het hele bed voor me alleen” beside “Toen had ik het hele schip voor me alleen.” Both nouns have one syllable and take *het*. Daniel is warm in bed. Thomas has just lost the taste of the wine. In Jozua, Daniel has the whole pear tree to himself for the time it takes news of a falling pear to reach the ground. In [Rechters](nl/12-Judges.md#L643) he thought he had the whole house to himself. In [Ur](nl/13-Ur.md#L511) the fifth echo turns to *je* — “Je hebt de hele weg voor je alleen.”

Keep Auke’s “Wil je mijn zondag hebben?” alongside “Je hebt hem” in Exodus. Finch becomes Vink in Jozua so the name can suggest the bird Anton meant to make.

## A first reading in Dutch

[Kit’s opening](nl/Genesis-proef.md) is a reading sample. Read it aloud before opening [the English](../Ur/01-Genesis.md). Where did you first smile? Where, if anywhere, did you first hear a translation? At what point did you think there might be somebody else in the room? Which sentence would you never say that way?

Auke and Kit independently arrived at “God, dacht ik, als het zo blijft regenen word ik straks nog wakker.” Morgen’s version leaves out *straks* and keeps *nog*. Keep *straks nog* in the working draft. All three leave *wakker* until the last possible moment.

### The first sitting

1. Kit takes Genesis through the blue string. Morgen takes [Thomas I](../Ur/02-Thomas.md) through the birthday surprise and [The Great Exhibition](../Ur/03a-The-Great-Exhibition.md) through the missing boys. Trade pages. Mark where the voice slips before checking sense, omissions and timing against English.
2. Try Morgen’s four beats aloud. *‘Wacht even.’ Het stopte. Ik wachtte even. ‘Ga maar door.’* Keep the paragraph breaks. In [Ruth](../Ur/14-Ruth.md#L979), Huub’s request to stop comes back as a question. Leave the reader free to decide what happened on page one. *Het gehoorzaamde* would settle it for them.
3. Put the last conversation in [Thomas VIII](../Ur/17-Thomas.md) beside the beginning. Try keeping *je* all the way through Daniel’s advice. Does the last line still change the temperature? A sudden *u* could make the point before the narrator gets to it. Check the return of *God* in the Aristotle paragraph too.
4. Ask a Dutch reader who hasn’t read the English to tell us what happened. If the light needs explaining or the two narrators sound interchangeable, revise the samples. Read the transition from Genesis into Thomas I in the offline copy.

### A note for the next translator

Read the opening rain alongside [the end of Samuel](../Ur/16-Samuel.md#L803). The speaker identifies someone by the night spent deciding how much rain to give. Daniel supplies “her” in his reply. See how long your language lets you wait. Dutch can begin with *Die hier de hele nacht…* and leave *haar* to Daniel.

For each pair of passages, record what a first-time reader can still be unsure of, and where the translation finds a joke of its own.

## From two chapters to a book

Use [the definitive order](../Ur/README.md) at English tag `v1.0.0`. There are 18 chapters assembled from 19 story files, then three afterwords. The earlier compiled manuscript has a different order. Translate from English for every language. Let the Dutch experience supply questions for the next translator.

- Keep drafts under `Translations/<language>/` with the original filenames. Keep samples outside that directory. Track each file’s English revision, drafter, second reader and state (draft, checked against English, read in sequence, ready). Flag changed English files for review on a new edition.
- Give recurring voices a consistent drafter where possible. Read adjacent chapters together when both drafts are in. The second reader checks the English, then reads across the join. Keep a short notebook of voices, forms of address, biblical titles, epigraph sources, repeated phrases and deliberate differences. Link each decision to its first use and a later test.
- Bring Auke choices that affect the story or a recurring voice. Leave ordinary wording to the language team. Have a fluent literary reader read the complete edition in sequence, including all three afterwords. Credit translators and readers as agreed.

## Building the illustrated translations

Use [the shared builder](../reader/README.md#building-the-book) for English and the translated editions. The same chapter text supplies the picture transcripts, the workshop wheel and the ten pages of Sussex. A partial edition includes the scenes in its available chapters.

## Reaching more readers

While Dutch is in review, try the same short passages in Spanish and Chinese. Use one illustrated spread and one Sussex page in both to catch layout problems early. Choose the next full edition by reader response and availability of a literary reviewer.

| Edition | First question to settle with readers |
| --- | --- |
| Nederlands (`nl`) | Does the voice travel between the Netherlands and Flanders? Try it with a reader in each. |
| Español (`es`) | Compare readings from Latin America and Spain. Pick a coherent voice and agree who uses *tú*, *usted* and which plural forms. |
| 中文 (`zh-Hans`, `zh-Hant`) | Pick the first readership with the reviewer. Test character names, biblical echoes, punctuation, line breaks and offline font coverage. Give each script and region its own editorial pass. |

For another language, hand over the English source revision, sample passages, notes on what the reader should discover when, and the offline checks. Invite a local reader to recommend where to share the sample. Ask whether they wanted to turn the page and where they would look for the rest of the book.

## Dutch review copy

Run `python3 Translations/build-reading.py` to rebuild the complete [illustrated draft](../www/nl/index.html) and its identical offline copy. Run `python3 Translations/build-sample.py` to rebuild the [Genesis sample](../www/nl/sample/index.html) at `/nl/sample/`. The [language selection page](../www/index.html) links to the full reading copy at `/nl/`. Both Dutch files include the book font and work offline.
