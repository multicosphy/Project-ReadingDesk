# From three lines of text to a note you can check

Use Python 3.10 or later. Run these commands from the folder containing `desk.py`. The CLI prints Chinese messages; the identifiers, filenames and commands below work as written. This exercise uses a fictional observation.

## Make a new library

```sh
python -X utf8 desk.py init ../my-reading
```

Choose a new folder **outside the checkout**. Do not point this command at an existing vault. The script creates a separate folder with a queue, a draft area and an index. You can open it as an Obsidian vault or use a text editor.

Save these three lines as UTF-8 text in `../my-reading/Inbox/articles/wick.txt`:

```text
Two trays held equal volumes of water.
The cotton wick stayed damp for six hours.
The paper wick dried after two hours.
```

```sh
python -X utf8 desk.py scan ../my-reading --dry-run
python -X utf8 desk.py scan ../my-reading
```

The preview reads eligible files to check versions. The second command updates `Home.md`. Find the line containing `wick`. Replace `ID` below with the twelve characters at the beginning of that line.

```sh
python -X utf8 desk.py read ../my-reading ID --list
python -X utf8 desk.py read ../my-reading ID
python -X utf8 desk.py draft ../my-reading ID
```

## Write down what you can defend

Open the JSON file named in the output under `Drafts/`. Keep `source`, `version` and `previous` exactly as generated. Replace everything from the line starting with `"title"` to the end with this fragment, including the closing brace:

```json
  "title": "Cotton and paper wicks",
  "question": "Which wick stayed damp longer?",
  "body": "In this trial the cotton wick stayed damp for four hours longer. The record doesn't say how thick the wicks were, so I wouldn't attribute the difference to the material alone.",
  "evidence": [
    {"file": 1, "location": "L2", "claim": "Cotton: six hours", "quote": "cotton wick stayed damp for six hours"},
    {"file": 1, "location": "L3", "claim": "Paper: two hours", "quote": "paper wick dried after two hours"}
  ],
  "complete": true,
  "next": ""
}
```

```sh
python -X utf8 desk.py publish ../my-reading ID
python -X utf8 desk.py check ../my-reading
```

Here `publish` means save a local note. It does not post online. You should find one note under `Notes/` and zero items pending. Follow the question in `Home.md` to the note. Each reference links to the file. For a text file, use the printed line number to find the passage.

Try changing `six` to `seven` in the draft **before** publishing. The command should reject the quote. It cannot tell whether the conclusion about thickness is fair. That part is yours to check.

## Bring your own material

Copy a few authorized files into `Inbox/papers`, `Inbox/books` or `Inbox/articles`. One folder immediately inside a category groups its direct files as one work. For a series, use filenames like `01.txt` and `02.txt`. Check their order with `read --list`, then use `--file 2`. The reader can limit output with `--start 1 --count 5`. These count extracted units, not necessarily printed pages.

| Source | Example location | What to check |
| --- | --- | --- |
| UTF-8 Markdown or TXT | `L3` | Original line numbers include skipped blanks. |
| HTML | `HTML body` | Whitespace is normalized. No scripts run. |
| EPUB | `EPUB spine 2` | Use the spine position, not a reader's page counter. |
| PDF | `PDF p.7` | Physical page, starting at 1. Install optional `pypdf` in your own environment with `python -m pip install pypdf`. No OCR. |

Copy a short, exact substring of the extracted text, up to 200 characters on one line. Check tables against the original page. Text extraction can drop minus signs and scramble columns.

If you stop midway, set `complete` to `false` and put the next section in `next`. Run `draft` again for the next chapter. A changed source gets a new draft too. Old notes remain, but links point to the current file. Keep copies of editions you may need to cite.

## Optional Zotero lookup

In the Zotero desktop app, enable the [local API](https://www.zotero.org/support/dev/web_api/v3/local_api). Tag a top-level item in your personal library, not just the attachment. Keep Zotero running. For a separate trial:

```sh
python -X utf8 desk.py init ../tagged-reading --tag desk-trial
python -X utf8 desk.py scan ../tagged-reading --dry-run
```

Use the same commands as above with this library path. The CLI requests item and attachment metadata over loopback. It doesn't read the PDF. Check `read --list`: link 1 selects the item; later links open PDF attachments, if present. For a manually checked passage in the first PDF, use `"file": 2`, a location like `"PDF p.7"` and `"quote": ""`. Don't use this mode as proof of a text match.

## Moving and maintaining a library

Back up the entire folder, including the hidden `.readingdesk.json`. Keep relative paths, note filenames, sequence numbers and the generated metadata format intact. Edit the prose below the metadata. Keep personal essays outside the managed `Notes/` folder. If you've manually changed `Home.md`, preserve it elsewhere before rebuilding the index with `scan`. Use `check` to check the index and missing sources; it does not reread historical quotes. Use one writer at a time, particularly on synced storage.

Use only trusted documents. A Markdown viewer can load external images. Keep your library outside version control. The Python program doesn't call an AI model. Sharing text with an agent is a separate decision governed by that provider's data policy.

[Back to ReadingDesk](../README.en.md) · [Standalone reader](../skills/readingdesk-paper-reader/SKILL.md) · [Library skill](../skills/reading-desk/SKILL.md)
