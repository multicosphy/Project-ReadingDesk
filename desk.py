"""ReadingDesk: a local reading queue and evidence-linked Markdown library."""

import argparse
from contextlib import contextmanager, nullcontext
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys
from tempfile import NamedTemporaryFile
from urllib.parse import quote

from extract import iter_pages, EMPTY_PAGE
import zotero

KINDS = {"papers": "论文", "books": "书籍", "articles": "文章与专题"}
FORMATS = {".pdf", ".epub", ".md", ".txt", ".html", ".htm"}
MARKER = ".readingdesk.json"
INDEX = "Home.md"
HERE = Path(__file__).resolve().parent


def safe(path):
    if path.is_symlink() or (path.exists() and getattr(path.lstat(), "st_reparse_tag", 0)
                             == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)):
        raise ValueError(f"拒绝链接或联接目录：{path.name}")
    return path


def create(path, text):
    safe(path)
    data = text.encode("utf-8")
    temp = NamedTemporaryFile(dir=path.parent, prefix=".writing-", delete=False)
    try:
        with temp:
            temp.write(data)
        if os.name == "nt":
            os.rename(temp.name, path)
        else:
            os.link(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


@contextmanager
def writer(root):
    # The OS releases this local lock even when a writer crashes.
    with safe(root / MARKER).open("r+b") as handle:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def load(path):
    obj = json.loads(safe(path).read_text("utf-8-sig"))
    if not isinstance(obj, dict):
        raise ValueError(f"{path.name} 应为 JSON 对象")
    return obj


def init(root, tag=None):
    if tag is not None and (not tag.strip() or "||" in tag or tag.startswith("\\-")):
        raise ValueError("请指定一个非空的 Zotero 标签")
    root.mkdir()
    for kind in KINDS:
        (root / "Inbox" / kind).mkdir(parents=True)
    for folder in ("Notes", "Drafts"):
        (root / folder).mkdir()
    create(root / MARKER, dump({"format": 1, "zotero_tag": tag}))
    index(root, [], [])


def config(root):
    cfg = load(root / MARKER)
    if cfg.get("format") != 1:
        raise ValueError("未知书库版本")
    for folder in ("Notes", "Drafts", "Inbox", *("Inbox/" + k for k in KINDS)):
        if not safe(root / folder).is_dir():
            raise ValueError(f"书库缺少 {folder}")
    return cfg


def plain(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError("标题、出处和检索问题应是非空单行文字")
    return value.strip()


def escape(value):
    return re.sub(r"([\\\x60*_\[\]<>#|!&~$])", r"\\\1", plain(value))


def entries(directory):
    return sorted((safe(p) for p in directory.iterdir() if not p.name.startswith((".", "~"))),
                  key=lambda p: p.name)


def local_sources(root, *, fingerprint=True):
    for kind in KINDS:
        for entry in entries(root / "Inbox" / kind):
            group = entries(entry) if entry.is_dir() else [entry]
            files = [p for p in group if p.is_file() and p.suffix.lower() in FORMATS]
            if not files:
                continue
            version = sha256()
            links = []
            for p in files:
                rel = p.relative_to(root).as_posix()
                links.append(rel)
                if not fingerprint:
                    continue
                version.update(rel.encode("utf-8") + b"\0")
                content = sha256()
                with p.open("rb") as f:
                    for block in iter(lambda: f.read(1024 * 1024), b""):
                        content.update(block)
                version.update(content.digest())
            yield {"id": entry.relative_to(root).as_posix(), "kind": kind,
                   "title": entry.name if entry.is_dir() else entry.stem,
                   "version": version.hexdigest(), "links": links}


def source_id(item):
    return sha256(item["id"].encode()).hexdigest()[:12]


def sources(root, tag):
    items = list(local_sources(root))
    if tag is not None:
        items.extend(zotero.sources(tag))
    result = {}
    for item in items:
        sid = source_id(item)
        if sid in result:
            raise ValueError("来源标识冲突")
        result[sid] = item
    return result


def notes(root):
    result = []
    for p in entries(root / "Notes"):
        if p.suffix != ".md" or not p.is_file():
            continue
        lines = p.read_text("utf-8-sig").splitlines()
        if not lines or lines[0] != "---" or "---" not in lines[1:]:
            raise ValueError(f"Notes 仅存放已收录的笔记，请检查 {p.name}")
        props = {}
        for line in lines[1:lines.index("---", 1)]:
            key, _, value = line.partition(": ")
            if key in ("source", "version", "title", "question", "next", "sequence"):
                props[key] = json.loads(value)
        if not all(isinstance(props.get(k), str) for k in ("source", "version", "title", "question", "next")):
            raise ValueError(f"笔记属性不完整：{p.name}")
        if type(props.get("sequence")) is not int or props["sequence"] < 1:
            raise ValueError(f"笔记序号无效：{p.name}")
        result.append(dict(props, file=p.name))
    result.sort(key=lambda n: n["sequence"])
    if [n["sequence"] for n in result] != list(range(1, len(result)+1)):
        raise ValueError("笔记序号重复或缺失，请检查 Notes 的历史版本")
    return result


def pending(items, history):
    latest = {n["source"]: n for n in history}
    for sid, src in items.items():
        prev = latest.get(src["id"])
        if not prev:
            yield sid, src, "待阅"
        elif prev["version"] != src["version"]:
            yield sid, src, "来源已更新"
        elif prev["next"]:
            yield sid, src, "续读：" + prev["next"]


def overview(history, queue):
    lines = ["# 阅读书桌", "", "## 接下来读", ""]
    for sid, src, status in queue:
        lines.append(f"- {escape(src['title'])} · {escape(status)} · {sid}")
    if not queue:
        lines.append("没有待处理的材料。")
    lines += ["", "## 按问题找笔记", ""]
    groups = {}
    for note in reversed(history):
        groups.setdefault(note["question"], []).append(note)
    if not groups:
        lines.append("把论文、书籍或文章放进 Inbox，运行 scan。")
    for question, group in groups.items():
        lines += ["### " + escape(question), ""]
        for note in group:
            lines.append(f"- [{escape(note['title'])}](Notes/{quote(note['file'])})")
        lines.append("")
    body = "\n".join(lines).strip() + "\n"
    return f"<!-- ReadingDesk {sha256(body.encode()).hexdigest()} -->\n" + body


def index(root, history, queue, check=False):
    target = safe(root / INDEX)
    content = overview(history, queue)
    if target.exists():
        previous = target.read_text("utf-8")
        if previous == content:
            return
        header, _, body = previous.partition("\n")
        if header != f"<!-- ReadingDesk {sha256(body.encode()).hexdigest()} -->":
            raise ValueError("Home.md 有手动修改，请先将它另存并移出，再运行 scan")
    if check:
        raise ValueError("索引已变化，请运行 scan")
    with NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=root, delete=False) as f:
        f.write(content)
    os.replace(f.name, target)


def draft_for(src, history):
    last = next((n for n in reversed(history) if n["source"] == src["id"]), None)
    return {"source": src["id"], "version": src["version"], "previous": last["sequence"] if last else 0,
            "title": src["title"], "question": "", "body": "",
            "evidence": [{"file": 1, "location": "", "claim": "", "quote": ""}],
            "complete": True, "next": ""}


def proof(root, src, evidence):
    if not isinstance(evidence, list) or not evidence:
        raise ValueError("至少需要一条出处")
    results = []
    for row in evidence:
        if not isinstance(row, dict):
            raise ValueError("出处格式错误")
        number = row.get("file")
        if type(number) is not int or not 1 <= number <= len(src["links"]):
            raise ValueError("原件编号超出范围")
        link = src["links"][number - 1]
        where, claim = plain(row.get("location")), escape(row.get("claim"))
        if src["id"].startswith("zotero:"):
            if row.get("quote"):
                raise ValueError("Zotero 模式不提取文字，请留空 quote，人工核对原文")
            label = "人工定位"
            if link.startswith("zotero://open-pdf") and re.fullmatch(r"PDF p\.[1-9]\d*", where):
                link += "?page=" + where.split(".")[-1]
        else:
            snippet = plain(row.get("quote"))
            if len(snippet) > 200:
                raise ValueError("请提供 200 字符以内的原文短引")
            found = any(pos == where and text != EMPTY_PAGE and snippet in text
                        for pos, text in iter_pages(root / link))
            if not found:
                raise ValueError(f"第 {number} 份原件在指定位置找不到短引，请核对版本和定位")
            link = "../" + quote(link)
            if where.startswith("PDF p."):
                link += "#page=" + where.split(".")[-1]
            label = "短引匹配"
        results.append(f"- {claim}　[原件 {number} · {escape(where)}]({link}) · {label}")
    return results


def draft_path(root, sid, src, history):
    data = draft_for(src, history)
    rev = sha256(src["version"].encode()).hexdigest()[:10]
    return root / "Drafts" / f"{sid}-{rev}-{data['previous']}.json"


def publish(root, sid, src, history):
    expected = draft_for(src, history)
    path = draft_path(root, sid, src, history)
    if not path.is_file():
        raise ValueError("没有当前版本的草稿，请先运行 draft")
    draft = load(path)
    if any(expected[k] != draft.get(k) for k in ("source", "version", "previous")):
        raise ValueError("材料或前次笔记已变化，请核对草稿")
    title = plain(draft.get("title"))
    question = plain(draft.get("question"))
    body = draft.get("body")
    if not isinstance(body, str) or not body.strip() or "\0" in body or "\ufffd" in body:
        raise ValueError("请写入有效正文")
    nxt = draft.get("next", "")
    if type(draft.get("complete")) is not bool or (draft["complete"] and nxt != ""):
        raise ValueError("complete 应为布尔值，读完时 next 应为空")
    if not draft["complete"]:
        nxt = plain(nxt)
    citations = proof(root, src, draft.get("evidence"))
    sequence = len(history) + 1
    props = dict(title=title, question=question, source=src["id"], version=src["version"],
                 sequence=sequence, kind=src["kind"], updated=date.today().isoformat(), next=nxt)
    fields = [k + ": " + json.dumps(v, ensure_ascii=False) for k, v in props.items()]
    lines = ["---", *fields, "---", "# " + escape(title), "", body.strip(), "",
             "## 出处", "", *citations]
    if nxt:
        lines += ["", "下次从这里读起：" + escape(nxt)]
    if expected["previous"]:
        prev = history[expected["previous"]-1]
        lines += ["", f"[上次读到这里]({quote(prev['file'])})"]
    lines += ["", "[阅读书桌](../Home.md)"]
    stem = re.sub(r'[\\/:*?"<>|#\[\]\x00-\x1f]', "-", title)[:48].strip(". ")
    target = root / "Notes" / f"{sequence:04d} {stem}.md"
    create(target, "\n".join(lines) + "\n")
    return target


def show_source(root, src, args):
    if args.list or src["id"].startswith("zotero:"):
        for n, link in enumerate(src["links"], 1):
            print(f"{n}. {link}")
    if args.list:
        return
    if src["id"].startswith("zotero:"):
        print("请在 Zotero 人工核对，程序不读取附件。")
        return
    if not 1 <= args.file <= len(src["links"]) or min(args.start, args.count) < 1:
        raise ValueError("文件编号、起点或数量无效")
    for n, (pos, text) in enumerate(iter_pages(root / src["links"][args.file-1]), 1):
        if n >= args.start:
            print(f"[{pos}] {text}")
        if n >= args.start + args.count - 1:
            break


def main(argv=None):
    parser = argparse.ArgumentParser(description="ReadingDesk · 本地阅读与出处核对")
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("init", "demo", "scan", "read", "draft", "publish", "check"):
        sub = commands.add_parser(name)
        sub.add_argument("desk", type=Path)
        if name == "init":
            sub.add_argument("--tag", help="只查询 Zotero 中带此标签的个人条目")
        if name in ("read", "draft", "publish"):
            sub.add_argument("id", help="scan 显示的标识")
        if name == "read":
            sub.add_argument("--list", action="store_true")
            sub.add_argument("--file", type=int, default=1)
            sub.add_argument("--start", type=int, default=1)
            sub.add_argument("--count", type=int, default=10)
        if name == "scan":
            sub.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    root = safe(args.desk).resolve()
    if root.is_relative_to(HERE):
        raise ValueError("书库必须放在项目目录之外")
    if args.action in ("demo", "init"):
        init(root, getattr(args, "tag", None))
        if args.action == "demo":
            from example import populate
            populate(root)
        print("打开", root.name + "/Home.md")
        return
    cfg = config(root)
    tag = cfg["zotero_tag"]
    if args.action == "read":
        for src in local_sources(root, fingerprint=False):
            if source_id(src) == args.id:
                return show_source(root, src, args)
        if tag is not None:
            for src in zotero.sources(tag):
                if source_id(src) == args.id:
                    return show_source(root, src, args)
        raise ValueError("请从 scan 选取有效标识")
    readonly = args.action == "check" or (args.action == "scan" and args.dry_run)
    with nullcontext() if readonly else writer(root):
        update(root, tag, args)


def update(root, tag, args):
    items = sources(root, tag)
    history = notes(root)
    if args.action in ("draft", "publish"):
        if args.id not in items:
            raise ValueError("请从 scan 选取有效标识")
        src = items[args.id]
        if not any(row[0] == args.id for row in pending(items, history)):
            raise ValueError("已经读完这个版本")
        if args.action == "draft":
            target = draft_path(root, args.id, src, history)
            if not safe(target).exists():
                create(target, dump(draft_for(src, history)))
            print("请编辑 Drafts/" + target.name)
            return
        index(root, history, list(pending(items, history)))
        target = publish(root, args.id, src, history)
        print("已收录", target.name)
        history = notes(root)
    queued = list(pending(items, history))
    if args.action == "check":
        index(root, history, queued, check=True)
        missing = {n["source"] for n in history} - {s["id"] for s in items.values()}
        if missing:
            raise ValueError(f"{len(missing)} 个来源不在当前书库，请检查标签或路径")
        print(f"索引一致，{len(history)} 篇笔记，{len(queued)} 项待阅或待续")
    else:
        if not getattr(args, "dry_run", False):
            index(root, history, queued)
        for sid, src, status in queued:
            print(sid, KINDS[src["kind"]], src["title"], status)
        print(f"{len(queued)} 项待阅或待续")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"ReadingDesk: {error}")
