![ReadingDesk](docs/mast.png)

Find notes by the question you were asking. ReadingDesk keeps a local Markdown index of your reading, with links back to the passages you noted.

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong><br>
  <a href="docs/guide.md">Guide</a> · <a href="docs/reading.md">Reading notes</a> · <a href="skills/reading-desk/SKILL.md">Agent Skill</a> · <a href="https://github.com/multicosphy/Project-ReadingDesk/actions/workflows/check.yml">Tests</a> · <a href="LICENSE">License</a>
</p>

![Demo notes laid out with the reading index on the left and a note with source references on the right](docs/sample.png)

*A fictional example, laid out with the index on the left and a note on the right.*

## Read a sample note

[Download the ZIP](https://github.com/multicosphy/Project-ReadingDesk/archive/refs/heads/main.zip), unzip it, and open a terminal in the folder containing `desk.py`. Or clone the repository:

```sh
git clone https://github.com/multicosphy/Project-ReadingDesk.git
cd Project-ReadingDesk
```

Run this with Python 3.10 or later. No dependencies are needed for the demo.

```sh
python -X utf8 desk.py demo ../reading-demo
```

Open `../reading-demo/Home.md` in a Markdown preview and follow a reference from a note back to its source. You don't need to connect your library or use Obsidian. CLI messages and the detailed guides are currently mostly in Chinese.

## How it fits into your reading

- **Follow a question across fields.** File notes from different disciplines under the same question so you can compare what each field means by a term and what it counts as evidence. See [Reading notes](docs/reading.md).
- **Pick up where you stopped.** Leave yourself a chapter or section to return to. When a source changes, a scan brings it back into the queue without replacing your earlier notes. See the [Guide](docs/guide.md).
- **Check a reference.** For local files, ReadingDesk checks that a short quote appears where the note says it does. PDF text extraction needs the optional `pypdf` package. The Zotero lookup fetches metadata for a tag you choose, not attachment text. Check those passages in Zotero itself. See the [Guide](docs/guide.md).

## Read with Codex

ReadingDesk has no built-in model and doesn't write notes for you. You can write them yourself or give Codex the [ReadingDesk Skill](skills/reading-desk/SKILL.md) and tell it what to read:

> Use the ReadingDesk Skill and read only the article I selected. What evidence does the author give for the main claim? Show me a short note with source locations here in chat. Don't save it yet.
