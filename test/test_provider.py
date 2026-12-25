"""Tests for the pyradios MediaProvider plugin (network-free)."""
from unittest.mock import MagicMock

import pytest
from mediavocab import MediaType, Release, Signals, StreamMode, Work

from ovos_media_provider_pyradios import (
    PyRadiosMediaProvider,
    station_to_release,
)


# A representative radio-browser station dict (trimmed to the fields used).
SAMPLE_STATION = {
    "name": "BBC Radio 1",
    "url": "http://stream.example/bbc1",
    "url_resolved": "http://stream.example/bbc1.mp3",
    "favicon": "http://example/bbc1.png",
    "tags": "pop,top 40,charts",
    "codec": "MP3",
    "bitrate": 128,
    "language": "english",
    "countrycode": "GB",
    "stationuuid": "abc-123",
    "clickcount": 3000,
}


def test_instantiation():
    provider = PyRadiosMediaProvider()
    assert provider.name == "pyradios"


def test_station_to_release_builds_valid_release():
    rel = station_to_release(SAMPLE_STATION)
    assert isinstance(rel, Release)
    assert isinstance(rel.work, Work)
    assert rel.work.media_type == MediaType.RADIO
    assert rel.work.title == "BBC Radio 1"
    assert rel.work.content_genres == ["pop", "top 40", "charts"]
    assert rel.uri == "http://stream.example/bbc1.mp3"
    assert rel.image == "http://example/bbc1.png"
    assert rel.codec == "MP3"
    assert rel.bitrate == "128"
    assert rel.stream_mode == StreamMode.CONTINUOUS
    assert rel.external_ids["radio_browser_uuid"] == "abc-123"
    assert 0.0 <= rel.match_confidence <= 1.0


def test_station_to_release_without_language_codec_or_bitrate():
    # radio-browser leaves these empty (bitrate 0) for many stations
    station = dict(SAMPLE_STATION, language="", codec="", bitrate=0, countrycode="")
    rel = station_to_release(station)
    assert isinstance(rel, Release)
    assert rel.work.language == ""
    assert rel.work.broadcaster_country == ""
    assert rel.codec == ""
    assert rel.bitrate == ""


def test_station_to_release_skips_unplayable():
    assert station_to_release({"name": "no url"}) is None
    assert station_to_release({"url": "http://x"}) is None


def test_search_empty_signals_returns_empty():
    provider = PyRadiosMediaProvider()
    assert provider.search(Signals(title="")) == []
    assert provider.search(Signals()) == []


def test_search_maps_stations_to_releases():
    """search() drives RadioBrowser.search and returns list[Release] built
    from each station dict."""
    provider = PyRadiosMediaProvider()

    fake_rb = MagicMock()
    fake_rb.search.return_value = [SAMPLE_STATION]
    provider._rb = fake_rb

    results = provider.search(Signals(title="bbc radio 1"))

    fake_rb.search.assert_called_once()
    _, kwargs = fake_rb.search.call_args
    assert kwargs["name"] == "bbc radio 1"

    assert isinstance(results, list)
    assert len(results) == 1
    assert all(isinstance(r, Release) for r in results)
    r = results[0]
    assert isinstance(r.work, Work)
    assert r.work.media_type == MediaType.RADIO
    assert r.work.title == "BBC Radio 1"


def test_search_passes_tag_list_for_genres():
    provider = PyRadiosMediaProvider()
    fake_rb = MagicMock()
    fake_rb.search.return_value = []
    provider._rb = fake_rb

    provider.search(Signals(content_genres=["jazz", "blues"]))

    _, kwargs = fake_rb.search.call_args
    assert kwargs["tag_list"] == "jazz,blues"


def test_search_swallows_per_item_errors():
    provider = PyRadiosMediaProvider()
    fake_rb = MagicMock()
    # one unplayable (skipped), one good
    fake_rb.search.return_value = [{"name": "broken"}, SAMPLE_STATION]
    provider._rb = fake_rb

    results = provider.search(Signals(title="anything"))
    assert [r.work.title for r in results] == ["BBC Radio 1"]


def test_search_swallows_backend_error():
    provider = PyRadiosMediaProvider()
    fake_rb = MagicMock()
    fake_rb.search.side_effect = RuntimeError("boom")
    provider._rb = fake_rb

    assert provider.search(Signals(title="x")) == []


def test_the_station_asked_for_by_name_ranks_first():
    p1 = {**SAMPLE_STATION, "name": "DR P1", "clickcount": 120}
    popular = {**SAMPLE_STATION, "name": "DR P1 Kultur", "clickcount": 5000}
    other = {**SAMPLE_STATION, "name": "Radio 100", "clickcount": 9000}
    exact = station_to_release(p1, "dr p1").match_confidence
    near = station_to_release(popular, "dr p1").match_confidence
    far = station_to_release(other, "dr p1").match_confidence
    assert exact == 0.95
    assert exact > near > far
    # above a provider's video that only mentions the name (~0.6)
    assert exact > 0.6


def test_no_query_keeps_the_popularity_ranking():
    rel = station_to_release({**SAMPLE_STATION, "clickcount": 1000})
    assert rel.match_confidence == 1.0


def test_search_ranks_by_name():
    provider = PyRadiosMediaProvider()
    provider._rb = MagicMock()
    provider._rb.search.return_value = [
        {**SAMPLE_STATION, "name": "DR P1 Kultur", "clickcount": 5000},
        {**SAMPLE_STATION, "name": "DR P1", "clickcount": 100},
    ]
    rels = provider.search(Signals.as_query(title="DR P1"))
    best = max(rels, key=lambda r: r.match_confidence)
    assert best.work.title == "DR P1"


@pytest.mark.parametrize("country", ["GB", ""])
def test_the_work_has_the_country_of_the_broadcaster(country):
    from mediavocab.text.compare import work_hash

    work = station_to_release(dict(SAMPLE_STATION, countrycode=country)).work
    slots = {"production_country", "publication_country", "broadcaster_country"}
    expected = Work(**work.model_dump(exclude=slots), broadcaster_country=country)

    assert work == expected
    assert work.model_dump() == expected.model_dump()
    assert work_hash(work) == work_hash(expected)
