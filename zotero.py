"""Read tagged items from the local Zotero library, without opening files."""

import json
import re
from http.client import HTTPConnection, HTTPException
from urllib.parse import urlencode


_LIMIT = 100
_KINDS = {
    "book": "books",
    "bookSection": "books",
    "journalArticle": "papers",
    "conferencePaper": "papers",
    "preprint": "papers",
    "thesis": "papers",
    "report": "papers",
    "manuscript": "papers",
}


def _page(path):
    # Direct HTTP has no environment proxy or redirect handling.
    conn = HTTPConnection("127.0.0.1", 23119, timeout=10)
    try:
        conn.request("GET", path)
        with conn.getresponse() as response:
            if response.status != 200:
                raise OSError(f"Zotero returned HTTP {response.status}")
            total = response.getheader("Total-Results")
            rows = json.loads(response.read())
    except HTTPException as exc:
        raise OSError("Invalid Zotero HTTP response") from exc
    except RecursionError as exc:
        raise ValueError("Invalid Zotero JSON") from exc
    finally:
        conn.close()
    if not isinstance(rows, list) or len(rows) > _LIMIT:
        raise ValueError("Invalid Zotero page")
    return rows, int(total) if total is not None else None


def _items(endpoint, **filters):
    seen = set()
    total = None
    while True:
        start = len(seen)
        query = urlencode(dict(filters, start=start, limit=_LIMIT), doseq=True)
        rows, count = _page(f"/api/users/0/items/{endpoint}?{query}")
        if start and count != total:
            raise ValueError("Zotero result count changed during pagination")
        total = count
        if total is not None and (start + len(rows) > total or (not rows and start < total)):
            raise ValueError("Inconsistent Zotero result count")
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("data"), dict):
                raise ValueError("Invalid Zotero item")
            data = row["data"]
            key = row.get("key")
            version = row.get("version")
            if not isinstance(key, str) or not re.fullmatch("[A-Z0-9]{8}", key):
                raise ValueError("Invalid Zotero item key")
            if key in seen or data.get("key", key) != key:
                raise ValueError("Duplicate or inconsistent Zotero item key")
            if type(version) is not int or version < 0:
                raise ValueError("Invalid Zotero item version")
            seen.add(key)
            yield key, version, data
        if len(seen) == total or (total is None and len(rows) < _LIMIT):
            return


def sources(tag: str) -> list[dict]:
    """Return reading sources for one literal tag, never a Boolean search."""
    if not isinstance(tag, str) or not tag.strip() or "||" in tag or tag.startswith("\\-"):
        raise ValueError("Expected a single non-empty Zotero tag")
    literal = "\\" + tag if tag.startswith("-") else tag
    excluded = ("-attachment", "-note", "-annotation")
    result = []
    for key, version, data in _items("top", tag=literal, itemType=excluded):
        tags = data.get("tags", [])
        if not isinstance(tags, list):
            raise ValueError("Invalid Zotero tags")
        if not any(isinstance(t, dict) and t.get("tag") == tag for t in tags):
            continue
        item_type = data.get("itemType")
        if not isinstance(item_type, str) or not item_type:
            raise ValueError("Invalid Zotero item type")
        if data.get("parentItem") or "-" + item_type in excluded:
            continue
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Missing Zotero title")

        attachments = []
        for child, revision, info in _items(f"{key}/children", itemType="attachment"):
            if info.get("itemType") == "attachment" and info.get("parentItem") == key:
                attachments.append((child, revision, info.get("contentType") == "application/pdf"))

        versions = [str(version)]
        links = [f"zotero://select/library/items/{key}"]
        for child, revision, is_pdf in sorted(attachments):
            versions.append(f"{child}:{revision}")
            if is_pdf:
                links.append(f"zotero://open-pdf/library/items/{child}")
        result.append({
            "id": f"zotero:{key}",
            "kind": _KINDS.get(item_type, "articles"),
            "title": title,
            "version": "|".join(versions),
            "links": links,
        })
    return result
