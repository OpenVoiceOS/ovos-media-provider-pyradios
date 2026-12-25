# Use from Python

<!-- agent-hint
covers: PyRadiosMediaProvider, search() and station_to_release()
source: ovos_media_provider_pyradios/__init__.py, test/test_service_name.py
generated: no
verify: python3 docs/check_examples.py
see: search.md
-->

The package has a provider class and a function that converts one radio-browser station. Use
them to search for stations without OpenVoiceOS, or to test a station record.

## Search by genre

```python
from mediavocab import Signals
from ovos_media_provider_pyradios import PyRadiosMediaProvider

provider = PyRadiosMediaProvider()
for release in provider.search(Signals(content_genres=["jazz", "blues"])):
    print(release.work.title, release.uri)
```

The plugin calls the `pyradios` client with `tag_list="jazz,blues"`. The output depends on the
station directory.

## The provider class

`PyRadiosMediaProvider(config=None)` takes a configuration dictionary. It reads the key
`max_results`.

| Attribute | Value |
|---|---|
| `name` | `pyradios` |
| `SERVED_MEDIA` | `{MediaType.RADIO}` |
| `max_results` | the configured number, `10` by default |
| `rb` | the `pyradios.RadioBrowser` client, made on first use |

The method that a caller uses is `search()`:

```text
search(signals: Signals, lang: str = 'en-us', *, supported_playback_types: Optional[Set[str]] = None, blocked_genres: Optional[Set[str]] = None, region: Optional[str] = None, session_id: Optional[str] = None) -> List[Release]
```

It reads `signals` and `lang`. It accepts the other arguments, which are part of the
MediaProvider interface, and does not read them. [Station search](search.md) gives the rules.

## Convert one station

```text
station_to_release(station: dict, query: str = '') -> Optional[Release]
```

The function returns `None` for a station without a name or without a stream URL. `query` is the
station name that the user asked for. It changes `match_confidence`.

This example needs no network:

```python
from ovos_media_provider_pyradios import station_to_release

station = {"name": "TSF Jazz", "url_resolved": "http://tsfjazz.ice.infomaniak.ch/tsfjazz-high.mp3",
           "codec": "MP3", "bitrate": 128, "countrycode": "FR", "clickcount": 300}
release = station_to_release(station, "tsf jazz")
print(release.work.title, release.match_confidence)
# TSF Jazz 0.95
```

---
[← Service name words](languages.md) · [Home](index.md)
