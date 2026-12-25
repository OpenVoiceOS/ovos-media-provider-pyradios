# Service name words

<!-- agent-hint
covers: the service name words that search() removes from a title, for each language
source: ovos_media_provider_pyradios/locale/, ovos_media_provider_pyradios/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: search.md
-->

A request can name the service, as in "tsf jazz on pyradios". This page shows the words that the
plugin removes from the title before it searches.

The `lang` argument of `search()` selects the file `locale/<lang>/pyradios.voc`. When a language
has no directory of its own, `ovos-spec-tools` selects a near language that has one, such as
another region of the same language. The plugin removes whole words and ignores letter case.
A title that holds only the service name starts no search, unless the request has genres.

In each row of this table with a file, the plugin searches for "tsf jazz".

| Language | File | Title example |
|---|---|---|
| pt-PT | pt-PT | tsf jazz no pyradios |
| pt-BR | pt-PT | tsf jazz no pyradios |
| es-CO | es-ES | tsf jazz en pyradios |
| fr-FR | fr-FR | tsf jazz sur pyradios |
| it-IT | it-IT | tsf jazz su pyradios |
| de-DE | de-DE | tsf jazz auf pyradios |
| nl-NL | nl-NL | tsf jazz op pyradios |
| da-DK | da-DK | tsf jazz på pyradios |
| kab | none | not supported |
| hi-IN | none | not supported |
| bn-IN | none | not supported |
| mwr | none | not supported |
| ca-ES | ca-ES | tsf jazz a pyradios |
| cs-CZ | cs-CZ | tsf jazz v pyradios |
| en-US | en-US | tsf jazz on pyradios |
| es-ES | es-ES | tsf jazz en pyradios |
| hu-HU | hu-HU | tsf jazz a pyradios |
| pl-PL | pl-PL | tsf jazz na pyradios |
| ru-RU | ru-RU | tsf jazz на pyradios |
| sv-FI | sv-FI | tsf jazz pyradios |
| sv-SE | sv-SE | tsf jazz på pyradios |

"Not supported" means that the service name stays in the search text.

The ca-ES file also removes the spelling `pi ràdio` and `pi ràdios`.

Two files also remove phrases that do not hold the service name:

| File | Phrases |
|---|---|
| cs-CZ | `o naladění` |
| sv-SE | `stämma in`, `vid stämma in`, `på stämma in`, `i stämma i` |

To print each file, run this command in a clone of the repository:

```bash
grep -r . ovos_media_provider_pyradios/locale
```

---
[← Station search](search.md) · [Home](index.md) · [Next →](python.md)
