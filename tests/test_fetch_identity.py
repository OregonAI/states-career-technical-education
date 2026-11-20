"""Seam: src.ingest.make_fetcher, the one way this corpus builds its Fetcher. Corpus rule 9: every request says
who we are (the toolkit's OregonAI-CivicCorpus/<version> token, no browser engine or platform token) and a bot
challenge is never worked around, so the toolkit's curl transport (`curl_on_challenge`, ADR-0018, awaiting the
owner's confirmation) stays off."""
import inspect
import re

import httpx
from corpus_toolkit.sources.fetch import Fetcher

from src import ingest as ing

_BROWSER = re.compile(r"Chrome|Chromium|Safari|Firefox|Edg/|AppleWebKit|Gecko|Windows NT|Macintosh|X11|Linux x86")
_OURS = re.compile(r"(?:^|[\s(;])OregonAI-CivicCorpus/\d")


class _Mocked(Fetcher):
    """The toolkit's Fetcher with the network faked and every request recorded."""
    sent: list = []
    kwargs: dict = {}

    def __init__(self, config, **kw):
        _Mocked.kwargs = dict(kw)

        def handler(request):
            _Mocked.sent.append(dict(request.headers))
            return httpx.Response(200, content=b"<html><body>ok</body></html>", headers={"Content-Type": "text/html"})
        super().__init__(config, **{"min_interval": 0, "transport": httpx.MockTransport(handler),
                                    "sleep": lambda s: None, **kw})

    __init__.__signature__ = inspect.signature(Fetcher.__init__)


def test_the_corpus_fetcher_does_not_turn_on_the_curl_challenge_fallback():
    _Mocked.kwargs = {}
    with ing.make_fetcher(ing.CONFIG, cls=_Mocked) as f:
        assert f.curl_on_challenge is False
    assert not _Mocked.kwargs.get("curl_on_challenge")


def test_the_fetcher_the_corpus_builds_sends_our_identity_and_nothing_that_overrides_it(tmp_path):
    _Mocked.sent = []
    with ing.make_fetcher(ing.CONFIG, cls=_Mocked) as f:
        f.snapshot("https://example.gov/page", tmp_path / "page.html")
    assert _Mocked.sent
    for headers in _Mocked.sent:
        ua = headers.get("user-agent")
        assert ua and _OURS.search(ua) and not _BROWSER.search(ua)
        assert not {"cookie", "sec-fetch-mode", "sec-ch-ua", "referer", "origin"} & set(headers)
