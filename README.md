# ovos-media-provider-pyradios

<!-- agent-hint
covers: what the plugin does, install, configuration, one Python example, links to the pages
source: ovos_media_provider_pyradios/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) MediaProvider plugin finds internet radio
stations on [radio-browser.info](https://www.radio-browser.info). The OCP pipeline loads the
plugin and calls its `search()` method, so you can ask for a station by name. The plugin uses
the [`pyradios`](https://github.com/andreztz/pyradios) client. It replaces the OCP search skill
[`ovos-skill-pyradios`](https://github.com/OpenVoiceOS/ovos-skill-pyradios).

## Install

```bash
uv pip install --prerelease=allow ovos-media-provider-pyradios "ovos-ocp-pipeline-plugin>=1.5.0a1"
```

Run the command in the Python environment that runs OpenVoiceOS, then restart OpenVoiceOS.

- `--prerelease=allow` is necessary. This package has only prerelease versions, and it needs a
  prerelease of `ovos-plugin-manager`.
- The OCP pipeline loads MediaProvider plugins from version 1.3.0a1. It reads the media types
  of a provider from version 1.5.0a1.
- The search needs an internet connection. The plugin reads no API key.

## What the plugin searches for

The plugin searches for the station name. A title can also name the service, as in
"tsf jazz on pyradios". The plugin removes "on pyradios" and searches for "tsf jazz".
[Service name words](docs/languages.md) lists the languages.

The OCP pipeline selects the result to play from the answers of all the providers. A request
for a station does not always play a result of this plugin.

## Configuration

The plugin works without configuration. To change a setting, add it to `mycroft.conf`:

```json
{
  "media_providers": {
    "pyradios": {
      "enabled": true,
      "max_results": 10
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `enabled` | `true` | `false` stops the load of this plugin. |
| `max_results` | `10` | The largest number of stations that one search asks radio-browser for. |

The OCP pipeline has its own optional block,
`intents.ovos-ocp-pipeline-plugin.media_providers`. When that block exists, the pipeline reads
it in place of the top-level `media_providers` block.

The entry point is `pyradios` in the group `opm.media.provider`.

## Example

You can call the provider from Python:

```python
from mediavocab import Signals
from ovos_media_provider_pyradios import PyRadiosMediaProvider

provider = PyRadiosMediaProvider({"max_results": 5})
for release in provider.search(Signals(title="BBC Radio 1")):
    print(release.match_confidence, release.work.title, release.uri)
```

The example calls radio-browser.info, so the output depends on the station directory.

## Documentation

| Page | What you get there |
|---|---|
| [Station search](docs/search.md) | How a request becomes a search, and how stations are ranked |
| [Service name words](docs/languages.md) | The words that the plugin removes, for each language |
| [Use from Python](docs/python.md) | The class, the `search()` method and `station_to_release()` |
| [OVOS technical manual: Music & Radio](https://openvoiceos.github.io/beta-technical-manual/skill-examples-media/) | Radio and media playback in OpenVoiceOS |

## Related projects

- [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) finds and loads MediaProvider plugins.
- [`mediavocab`](https://github.com/TigreGotico/mediavocab) defines the `Signals`, `Work` and `Release` types.
- Other radio providers: [somafm](https://github.com/OpenVoiceOS/ovos-media-provider-somafm),
  [tunein](https://github.com/OpenVoiceOS/ovos-media-provider-tunein),
  [radio-tuga](https://github.com/TigreGotico/ovos-media-provider-radio-tuga),
  [radio-spain](https://github.com/TigreGotico/ovos-media-provider-radio-spain).

## License

[Apache-2.0](LICENSE)
