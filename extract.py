"""Read a single document without resolving or fetching external resources."""

import posixpath
import re
import zipfile
import zlib
from collections.abc import Iterator
from html.parser import HTMLParser
from pathlib import Path
from typing import BinaryIO
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

EMPTY_PAGE = "[未提取到文字，请查图或核对原页]"
_MAX_MEMBER = 8 * 1024 * 1024
_MAX_TOTAL = 64 * 1024 * 1024
_SKIP = {"head", "title", "script", "style", "template", "noscript", "iframe", "object", "svg"}
_VOID = set("area base br col embed hr img input link meta param source track wbr".split())
_BLOCK = set("article aside blockquote br div h1 h2 h3 h4 h5 h6 hr li p section td th tr".split())


def _hidden(tag: str, attrs: dict) -> bool:
    style = attrs.get("style") or ""
    return (
        tag in _SKIP or "hidden" in attrs
        or (attrs.get("aria-hidden") or "").lower() == "true"
        or bool(re.search(r"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*hidden)\b", style, re.I))
    )


class _Body(HTMLParser):
    """Accept HTML fragments too, but prefer an explicit body when present."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.skipped = []
        self.finished = False

    def handle_starttag(self, tag, attrs):
        if self.finished:
            return
        if tag == "body" and self.skipped in ([], ["head"]):
            self.parts.clear()
            self.skipped.clear()
        if self.skipped or _hidden(tag, dict(attrs)):
            if tag not in _VOID:
                self.skipped.append(tag)
        elif tag in _BLOCK:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if self.skipped:
            if tag == self.skipped[-1]:
                self.skipped.pop()
        elif tag == "body":
            self.finished = True
        elif tag in _BLOCK:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.skipped and not self.finished:
            self.parts.append(data)


def _xhtml_text(node: ET.Element) -> Iterator[str]:
    tag = node.tag.rsplit("}", 1)[-1].lower()
    if _hidden(tag, node.attrib):
        return
    if tag in _BLOCK:
        yield " "
    yield node.text or ""
    for child in node:
        yield from _xhtml_text(child)
        yield child.tail or ""
    if tag in _BLOCK:
        yield " "


def _epub(stream: BinaryIO) -> Iterator[tuple[str, str]]:
    with zipfile.ZipFile(stream) as book:
        remaining = _MAX_TOTAL

        def read_xml(name: str) -> ET.Element:
            nonlocal remaining
            info = book.getinfo(name)
            if info.flag_bits & 1:
                raise ValueError("不支持加密的 EPUB")
            if (
                info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                or info.file_size > min(_MAX_MEMBER, remaining)
                or info.compress_size > _MAX_TOTAL
                or info.file_size > 200 * info.compress_size
            ):
                raise ValueError("EPUB 压缩方式、解压大小或压缩比超限")
            with book.open(info) as member:
                raw = member.read(info.file_size + 1)
            if len(raw) != info.file_size:
                raise ValueError("EPUB 文件长度异常")
            remaining -= len(raw)
            data = raw.decode("utf-8-sig")
            if "<!ENTITY" in data or "\x00" in data:
                raise ValueError("不支持此 EPUB XML 编码或实体声明")
            return ET.fromstring(data)

        container = read_xml("META-INF/container.xml")
        rootfile = container.find("./{*}rootfiles/{*}rootfile")
        if rootfile is None:
            raise ValueError("EPUB 缺少内容目录")
        package = rootfile.attrib["full-path"]
        opf = read_xml(package)
        manifest = {
            item.attrib["id"]: item.attrib
            for item in opf.findall("./{*}manifest/{*}item")
        }
        spine = opf.findall("./{*}spine/{*}itemref")
        if not spine:
            raise ValueError("EPUB 缺少阅读顺序")
        for number, ref in enumerate(spine, 1):
            item = manifest[ref.attrib["idref"]]
            if item["media-type"] != "application/xhtml+xml":
                continue
            href = urlsplit(item["href"])
            path = unquote(href.path, errors="strict")
            name = posixpath.normpath(posixpath.join(posixpath.dirname(package), path))
            if href.scheme or href.netloc or name.startswith(("/", "../")) or "\\" in name:
                raise ValueError("EPUB 正文引用无效")
            body = read_xml(name).find("./{*}body")
            if body is None:
                raise ValueError("EPUB 页面缺少正文")
            text = " ".join("".join(_xhtml_text(body)).split())
            yield f"EPUB spine {number}", text or EMPTY_PAGE


def _pdf(stream: BinaryIO) -> Iterator[tuple[str, str]]:
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ValueError("读取 PDF 需要可选依赖 pypdf") from None

    try:
        reader = PdfReader(stream)
        if reader.is_encrypted:
            raise ValueError("加密的 PDF")
        for number, page in enumerate(reader.pages, 1):
            text = (page.extract_text() or "").strip()
            yield f"PDF p.{number}", text or EMPTY_PAGE
    except Exception:
        # Malformed PDFs can raise both library and built-in exceptions.
        raise ValueError("PDF 已加密、损坏或无法提取文字") from None


def iter_pages(path: Path) -> Iterator[tuple[str, str]]:
    """Yield one-based source locations and text, preserving empty pages."""
    suffix = path.suffix.lower()
    try:
        if suffix in {".md", ".txt"}:
            with path.open(encoding="utf-8-sig") as source:
                found = False
                for number, line in enumerate(source, 1):
                    if line.strip():
                        found = True
                        yield f"L{number}", line.rstrip("\r\n")
                if not found:
                    yield "L1", EMPTY_PAGE
        elif suffix in {".html", ".htm"}:
            body = _Body()
            body.feed(path.read_text(encoding="utf-8-sig"))
            body.close()
            yield "HTML body", " ".join("".join(body.parts).split()) or EMPTY_PAGE
        elif suffix in {".pdf", ".epub"}:
            with path.open("rb") as stream:
                yield from (_pdf(stream) if suffix == ".pdf" else _epub(stream))
        else:
            raise ValueError("不支持的文件类型")
    except UnicodeError:
        raise ValueError("文本不是有效的 UTF-8") from None
    except (OSError, KeyError, ET.ParseError, zipfile.BadZipFile, zlib.error,
            NotImplementedError, RecursionError, AssertionError, EOFError):
        raise ValueError("文件无法读取、结构损坏或不受支持") from None
