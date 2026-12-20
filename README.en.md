![ReadingDesk](docs/mast.png)

Find notes by the question you were asking. ReadingDesk keeps a local Markdown index of your reading, with links back to the passages you noted.

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong><br>
  <a href="docs/guide.en.md">Guide</a> · <a href="docs/copilot.en.md">Seminar note</a> · <a href="skills/readingdesk-paper-reader/SKILL.md">Paper Reader</a> · <a href="https://github.com/multicosphy/Project-ReadingDesk/actions/workflows/check.yml">Tests</a> · <a href="LICENSE">License</a>
</p>

![Demo notes laid out with the reading index on the left and a note with source references on the right](docs/sample.png)

*A fictional example, laid out with the index on the left and a note on the right.*

## Read one paper

Suppose a developer submitted code ten times and fell one test short each time. Does that person enter the average behind Copilot's 55.8% time saving?

[Read the seminar note](docs/copilot.en.md) · [Watch the library demo](https://github.com/multicosphy/Project-ReadingDesk/releases/tag/v0.2.0)

For a single paper, install **Paper Reader** in your project with Node.js and npx. You don't need Python or a library.

```sh
npx skills add multicosphy/Project-ReadingDesk --skill readingdesk-paper-reader -a codex
```

Start a new Codex chat with a paper you can share. Try this:

> $readingdesk-paper-reader I'm presenting Table 2. Ask me why the estimate changed in the last column. Wait for my answer, then check it against the table notes.

[Read the instructions](skills/readingdesk-paper-reader/SKILL.md). The skill uses your current agent. Its access to the paper depends on that agent and its privacy settings.

## Keep a local library

[Download the ZIP](https://github.com/multicosphy/Project-ReadingDesk/archive/refs/heads/main.zip), unzip it, and open a terminal in the folder containing `desk.py`. Or clone the repository:

```sh
git clone https://github.com/multicosphy/Project-ReadingDesk.git
cd Project-ReadingDesk
```

Run this with Python 3.10 or later. No dependencies are needed for the demo.

```sh
python -X utf8 desk.py demo ../reading-demo
```

Open `../reading-demo/Home.md` in a Markdown preview and follow a reference from a note back to its source. The demo and CLI messages are in Chinese. [Write your first note in English](docs/guide.en.md).

## How it fits into your reading

- **Follow a question across fields.** File notes from different disciplines under the same question so you can compare what each field means by a term and what it counts as evidence. See [Reading notes](docs/reading.md).
- **Pick up where you stopped.** Leave yourself a chapter or section to return to. When a source changes, a scan brings it back into the queue without replacing your earlier notes. See the [Guide](docs/guide.en.md).
- **Check a reference.** For local files, ReadingDesk checks that a short quote appears where the note says it does. PDF text extraction needs the optional `pypdf` package. The Zotero lookup fetches metadata for a tag you choose, not attachment text. Check those passages in Zotero itself. See the [Guide](docs/guide.en.md).

## Use Codex with a library

The separate `reading-desk` skill needs the Python project and an initialized library. Installing the skill alone won't install the program.

ReadingDesk has no built-in model and doesn't write notes for you. You can write them yourself or give Codex the [ReadingDesk Skill](skills/reading-desk/SKILL.md) and tell it what to read:

> Use the ReadingDesk Skill and read only the article I selected. What evidence does the author give for the main claim? Show me a short note with source locations here in chat. Don't save it yet.
