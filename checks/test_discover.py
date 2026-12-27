import csv
from io import BytesIO, StringIO

from research import discover


def test_imported_search_writes_to_callers_csv(monkeypatch):
    monkeypatch.setattr(discover.time, "sleep", lambda _: None)
    monkeypatch.setattr(discover, "urlopen", lambda *a, **kw: BytesIO(b'{"hits": 2}'))
    output = StringIO()
    discover.search(
        "test",
        "acid",
        "https://example.invalid",
        {"q": "acid"},
        lambda response: (response["hits"], ["a", None, "b"]),
        writer=csv.writer(output),
    )
    (row,) = csv.reader(output.getvalue().splitlines())
    assert row[1:] == ["test", "acid", "2", "a b", "https://example.invalid?q=acid"]
