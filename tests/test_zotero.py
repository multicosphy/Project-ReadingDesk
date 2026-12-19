import json
import unittest
from http.client import IncompleteRead
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

import zotero


def item(key="ABCD1234", version=7, **fields):
    data = {
        "itemType": "journalArticle",
        "title": "Fictional Studies",
        "tags": [{"tag": "desk"}],
        **fields,
    }
    return {"key": key, "version": version, "data": data}


def page(rows, total=None, status=200):
    response = MagicMock(status=status)
    response.__enter__.return_value = response
    response.getheader.return_value = str(len(rows) if total is None else total)
    response.read.return_value = json.dumps(rows).encode()
    return response


class ZoteroTests(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(zotero, "HTTPConnection")
        self.http = patcher.start()
        self.addCleanup(patcher.stop)
        self.conn = self.http.return_value

    def test_exact_tag_and_paginated_children(self):
        tag = "desk & notes+1"
        article = item(tags=[{"tag": "other"}, {"tag": tag}], extra="ignored")
        pdf = item("PDFX1234", 3, itemType="attachment", parentItem="ABCD1234",
                   contentType="application/pdf")
        other = item("TEXT1234", 2, itemType="attachment", parentItem="ABCD1234",
                     contentType="text/plain", filename="pretend.pdf")
        unrelated = item("FAKE1234", itemType="attachment", parentItem="ELSE1234",
                         contentType="application/pdf")
        self.conn.getresponse.side_effect = [
            page([item("MISS1234", tags=[{"tag": tag.upper()}])], 2),
            page([article], 2),
            page([other, unrelated], 3),
            page([pdf], 3),
        ]
        self.assertEqual(zotero.sources(tag), [{
            "id": "zotero:ABCD1234",
            "kind": "papers",
            "title": "Fictional Studies",
            "version": "7|PDFX1234:3|TEXT1234:2",
            "links": [
                "zotero://select/library/items/ABCD1234",
                "zotero://open-pdf/library/items/PDFX1234",
            ],
        }])
        for call in self.http.call_args_list:
            self.assertEqual(call.args, ("127.0.0.1", 23119))
        requests = []
        for call in self.conn.request.call_args_list:
            method, path = call.args
            self.assertEqual(method, "GET")
            url = urlsplit(path)
            params = parse_qs(url.query)
            requests.append((url.path, params["start"][0]))
            if url.path.endswith("/top"):
                self.assertEqual(params["tag"], [tag])
            else:
                self.assertEqual(params["itemType"], ["attachment"])
        self.assertEqual(requests, [
            ("/api/users/0/items/top", "0"),
            ("/api/users/0/items/top", "1"),
            ("/api/users/0/items/ABCD1234/children", "0"),
            ("/api/users/0/items/ABCD1234/children", "2"),
        ])

    def test_books_articles_and_standalone_attachments(self):
        self.conn.getresponse.side_effect = [
            page([item(itemType="book"), item("POST1234", itemType="webpage"),
                  item("FILE1234", itemType="attachment")]),
            page([]), page([]),
        ]
        sources = zotero.sources("desk")
        self.assertEqual([s["kind"] for s in sources], ["books", "articles"])
        self.assertEqual(sources[0]["links"], ["zotero://select/library/items/ABCD1234"])

    def test_literal_hyphen_and_empty_result(self):
        self.conn.getresponse.return_value = page([])
        self.assertEqual(zotero.sources("-desk"), [])
        query = urlsplit(self.conn.request.call_args.args[1]).query
        self.assertEqual(parse_qs(query)["tag"], [r"\-desk"])

    def test_invalid_tags_never_connect(self):
        for tag in (None, 2, "", " \n", "desk||other", r"\-desk"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                zotero.sources(tag)
        self.http.assert_not_called()

    def test_invalid_response(self):
        broken = page([])
        broken.read.return_value = b"{"
        for response in (broken, page({}), page([None]), page([item("../wrong")]),
                         page([item(version=True)]), page([item(title=None)]),
                         page([item(tags="desk")]), page([], 1)):
            self.conn.getresponse.side_effect = [response]
            with self.subTest(response=response), self.assertRaises(ValueError):
                zotero.sources("desk")

    def test_invalid_attachment_key(self):
        bad = item("bad/key!", itemType="attachment", parentItem="ABCD1234",
                   contentType="application/pdf")
        self.conn.getresponse.side_effect = [page([item()]), page([bad])]
        with self.assertRaises(ValueError):
            zotero.sources("desk")

    def test_repeated_page_fails(self):
        repeated = page([item(tags=[])], 2)
        self.conn.getresponse.side_effect = [repeated, repeated]
        with self.assertRaises(ValueError):
            zotero.sources("desk")

    def test_transport_failures_do_not_retry_or_redirect(self):
        for failure in (page([], status=302), page([], status=500),
                        IncompleteRead(b""), TimeoutError()):
            with self.subTest(failure=failure):
                self.conn.reset_mock()
                self.conn.getresponse.side_effect = [failure]
                with self.assertRaises(OSError):
                    zotero.sources("desk")
                self.conn.request.assert_called_once()
                self.conn.close.assert_called_once()
