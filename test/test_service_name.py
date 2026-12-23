"""Requests that name the service (network-free)."""
from unittest.mock import MagicMock

import pytest
from mediavocab import MediaType, Signals

from ovos_media_provider_pyradios import PyRadiosMediaProvider

# radio-browser.info: the fields that the provider reads
TSF_JAZZ = {"name": "TSF Jazz", "url_resolved": "http://tsfjazz.ice.infomaniak.ch/tsfjazz-high.mp3",
            "codec": "MP3", "bitrate": 128, "countrycode": "FR", "clickcount": 300}


def provider():
    p = PyRadiosMediaProvider()
    p._rb = MagicMock()
    p._rb.search.side_effect = lambda name, **_: [TSF_JAZZ] if name.lower() in "tsf jazz" else []
    return p


@pytest.mark.parametrize("lang,title", [
    ("en-US", "tsf jazz on pyradios"), ("en-US", "pyradios tsf jazz"),
    ("pt-PT", "tsf jazz no pyradios"), ("es-ES", "tsf jazz en pyradios"),
    ("fr-FR", "tsf jazz sur pyradios"), ("de-DE", "tsf jazz auf pyradios"),
    ("it-IT", "tsf jazz su pyradios"), ("ru-RU", "tsf jazz на pyradios"),
])
def test_the_service_name_is_not_searched(lang, title):
    p = provider()
    found = p.search(Signals(title=title, medium=MediaType.RADIO), lang=lang)
    assert p._rb.search.call_args.kwargs["name"] == "tsf jazz"
    assert [(r.work.title, r.match_confidence) for r in found] == [("TSF Jazz", 0.95)]


def test_the_service_alone_searches_nothing():
    p = provider()
    assert p.search(Signals(title="pyradios"), lang="en-US") == []
    p._rb.search.assert_not_called()


def test_only_radio_requests():
    assert PyRadiosMediaProvider.SERVED_MEDIA == {MediaType.RADIO}
    p = provider()
    assert p.search(Signals(title="tsf jazz", medium=MediaType.MUSIC), lang="en-US") == []
    assert p.search(Signals(title="tsf jazz", medium=MediaType.GENERIC), lang="en-US")
    assert p.search(Signals(title="tsf jazz"), lang="en-US")
