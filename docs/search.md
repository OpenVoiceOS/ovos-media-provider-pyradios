# Station search

<!-- agent-hint
covers: how search() turns Signals into a radio-browser query, station fields and ranking
source: ovos_media_provider_pyradios/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: languages.md, python.md
-->

This page shows what the plugin does with one request. Read it to learn why a station is in the
results, or why the results are empty.

## Example

A caller gives the title "tsf jazz on pyradios" and the media type radio. The plugin removes
"on pyradios" and asks radio-browser for stations with the name "tsf jazz". A station with the
name "TSF Jazz" gets the confidence 0.95.

```mermaid
flowchart TD
    A["search(signals, lang)"] --> B{"medium is empty,<br/>GENERIC or RADIO?"}
    B -- no --> E["empty list"]
    B -- yes --> C["remove the service name<br/>from the title"]
    C --> D{"a title or<br/>a genre is left?"}
    D -- no --> E
    D -- yes --> F["radio-browser search"]
    F --> G["one Release for each station<br/>with a name and a stream URL"]
```

## The query

`search()` reads three fields of `Signals`: `medium`, `title` and `content_genres`. The title is
the station name. The genres become a tag filter.

| `pyradios` parameter | Value |
|---|---|
| `limit` | `max_results` |
| `hidebroken` | `True` |
| `order` | `"clickcount"` |
| `reverse` | `True` |
| `name` | the title without the service name, when text is left |
| `tag_list` | the genres, joined with commas, when there are genres |

The plugin returns the stations in the order that radio-browser gives: most clicks first. It
does not sort them by confidence.

## Empty results

`search()` returns an empty list in these cases:

- The medium is not empty, not `GENERIC` and not `RADIO`.
- No title text is left and there are no genres. A request with no station name and no genre
  gets no station.
- The radio-browser client raises an error. The plugin writes the error to the log.

The plugin does not read `blocked_genres`, `supported_playback_types`, `region` or `session_id`.

## Station fields

Each station becomes a `Release` with a `Work` of the media type `RADIO`. The release has the
stream mode `CONTINUOUS` and the platform `radio-browser`.

| radio-browser key | Result |
|---|---|
| `name` | `work.title`. A station without a name is skipped. |
| `url_resolved` | `uri` |
| `url` | `uri`, when `url_resolved` is empty. A station without a URL is skipped. |
| `tags` | `work.content_genres`, in lower case |
| `language` | `work.language`, as the station gives it, for example `english` |
| `countrycode` | `work.broadcaster_country` |
| `stationuuid` | `external_ids["radio_browser_uuid"]` of the work and the release |
| `favicon` | `image` |
| `codec` | `codec` |
| `bitrate` | `bitrate`, as text. It is empty when the station gives `0` or nothing. |
| `clickcount` | a part of `match_confidence` |

When the conversion of a station raises an error, the plugin writes it to the log and skips
that station.

## Ranking

`match_confidence` is a number from 0 to 1, with 3 decimals. In the formulas, `clicks` is the
`clickcount` of the station.

| Case | Confidence |
|---|---|
| The search has genres only | `min(1.0, 0.5 + clicks / 2000.0)` |
| The station name is equal to the title | `0.95` |
| Each other station name | `min(0.9, 0.3 + 0.5 * likeness + 0.1 * popularity)` |

Before the comparison, the plugin changes both names to lower case and replaces punctuation,
except `_`, with spaces. Thus "TSF-Jazz" is equal to "tsf jazz", but "T.S.F. Jazz" is not.

- `likeness` is the `difflib.SequenceMatcher` ratio of the station name and the title.
- The plugin applies `max(likeness, 0.8)` when the title is one word of the station name. It
  does the same when the station name starts with the title and a space.
- `popularity` is `min(1.0, clicks / 2000.0)`.

The OCP pipeline multiplies the confidence by 100. It drops a result below its `min_score`
setting. The default `mycroft.conf` of `ovos-config` sets it to 40. Without this setting, the
pipeline uses 50.

The media type `RADIO` also covers news requests in the OCP pipeline. Thus the pipeline can ask
this provider for a news station by name.

---
[Home](index.md) · [Next →](languages.md)
