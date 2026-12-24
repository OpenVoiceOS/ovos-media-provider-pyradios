"""Compare the tables and signatures of the pages with the source files. Standard library only."""
import ast
import itertools
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[1]
PKG = ROOT / "ovos_media_provider_pyradios"
TREE = ast.parse((PKG / "__init__.py").read_text(encoding="utf-8"))
FUNCS = {n.name: n for n in ast.walk(TREE) if isinstance(n, ast.FunctionDef)}
failures = []


def check(what, documented, source):
    if documented != source:
        failures.append(f"{what}: page has {documented!r}, source has {source!r}")
    else:
        print(f"ok: {what}")


def page(name):
    return (ROOT / name).read_text(encoding="utf-8")


def table(text, header):
    """Rows of the table whose first header cell is ``header``, backticks removed."""
    lines = text.split(f"\n| {header} |", 1)[1].splitlines()[2:]
    rows = itertools.takewhile(lambda line: line.startswith("|"), lines)
    return [[c.strip().replace("`", "") for c in row.strip("|").split("|")] for row in rows]


def signature(func):
    args = ast.unparse(func.args).removeprefix("self, ")
    return f"{func.name}({args}) -> {ast.unparse(func.returns)}".replace("'Signals'", "Signals")


def expand(line):
    """The phrases of one .voc line with ``(a|b|)`` groups."""
    parts = [p[1:-1].split("|") if p.startswith("(") else [p] for p in re.split(r"(\([^)]*\))", line)]
    return {" ".join("".join(c).split()) for c in itertools.product(*parts)}


# entry point and configuration
project = tomllib.loads(page("pyproject.toml"))["project"]
(entry,) = project["entry-points"]["opm.media.provider"]
(default,) = [ast.literal_eval(n.args[1]) for n in ast.walk(FUNCS["__init__"])
              if isinstance(n, ast.Call) and n.args and ast.unparse(n.args[0]) == "'max_results'"]
readme = page("README.md")
config = json.loads(re.search(r"```json\n(.*?)```", readme, re.S)[1])
check("README config block", config["media_providers"][entry]["max_results"], default)
check("README max_results default", dict((r[0], r[1]) for r in table(readme, "Key"))["max_results"], str(default))
check("README entry point", f"`{entry}` in the group `opm.media.provider`" in readme, True)
check("python.md max_results default", f"`{default}` by default" in page("docs/python.md"), True)

# radio-browser query parameters
params = {}
for node in ast.walk(FUNCS["search"]):
    if isinstance(node, ast.AnnAssign) and ast.unparse(node.target) == "kwargs":
        for key, value in zip(node.value.keys, node.value.values):
            params[key.value] = ast.unparse(value).replace("self.", "").replace("'", '"')
    elif isinstance(node, ast.Assign) and ast.unparse(node.targets[0]).startswith("kwargs["):
        params[node.targets[0].slice.value] = None
search = page("docs/search.md")
documented = {r[0]: r[1] for r in table(search, "radio-browser parameter")}
check("query parameter names", sorted(documented), sorted(params))
for key, value in params.items():
    if value is not None:
        check(f"query parameter {key}", documented.get(key), value)

# station keys
keys = {n.args[0].value for name in ("station_to_release", "_station_confidence")
        for n in ast.walk(FUNCS[name])
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "station.get"}
check("station keys", sorted(r[0] for r in table(search, "radio-browser key")), sorted(keys))

# the Work and Release fields that each station key fills, through the local names
origin, fields = {}, {}


def station_keys(node):
    found = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "station.get":
            found.add(n.args[0].value)
        elif isinstance(n, ast.Name):
            found |= origin.get(n.id, set())
    return found


convert = list(ast.walk(FUNCS["station_to_release"]))
assigns = [n for n in convert if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)]
for node in sorted(assigns, key=lambda n: n.lineno):
    if ast.unparse(node.targets[0]) != "work":
        origin.setdefault(node.targets[0].id, set()).update(station_keys(node.value))
for node in convert:
    if isinstance(node, ast.Call) and ast.unparse(node.func) in ("Work", "Release"):
        for kw in node.keywords:
            for key in station_keys(kw.value):
                fields.setdefault(key, set()).add(("work." if ast.unparse(node.func) == "Work" else "") + kw.arg)

# these two keys do not reach a field through a local name
(uuid,) = [n for n in convert if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]).startswith("external_ids[")]
fields["stationuuid"] = {ast.unparse(uuid.targets[0]).replace("'", '"')}
if any(isinstance(n, ast.Call) and ast.unparse(n.func) == "_station_confidence" for n in convert):
    fields["clickcount"] = {"match_confidence"}

every_field = set().union(*fields.values())
for key, result in table(search, "radio-browser key"):
    named = set(re.findall(r'external_ids\["\w+"\]|[\w.]*\w', result)) & every_field
    check(f"station key {key} fills {sorted(named)}", bool(named) and named <= fields.get(key, set()), True)

# ranking formulas
body = list(ast.walk(FUNCS["_station_confidence"]))
returns = sorted((n for n in body if isinstance(n, ast.Return)), key=lambda n: n.lineno)
formulas = [ast.unparse(n.value.args[0] if isinstance(n.value, ast.Call) else n.value) for n in returns]
check("ranking formulas", [r[1] for r in table(search, "Case")], formulas)
for node in body:
    if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) in ("likeness", "popularity"):
        value = ast.unparse(node.value)
        if value.startswith(("max(", "min(")):
            check(f"ranking term {value}", f"`{value}`" in search, True)

# locale files
languages = page("docs/languages.md")
vocs = {d.name: set().union(*map(expand, (d / "pyradios.voc").read_text(encoding="utf-8").splitlines()))
        for d in (PKG / "locale").iterdir()}
rows = table(languages, "Language")
check("languages with a directory", sorted(r[0] for r in rows if r[0] == r[1]), sorted(vocs))
primary = {d.split("-")[0] for d in vocs}
for lang, used, title in rows:
    if used == "none":
        check(f"no file for {lang}", lang.split("-")[0] in primary, False)
    else:
        check(f"same language {lang} and {used}", used.split("-")[0], lang.split("-")[0])
        check(f"title example {lang}", title.removeprefix("tsf jazz ") in vocs[used], True)
extra = {lang: sorted(p for p in phrases if p and not re.search("pyradio|pi ràdio", p, re.I))
         for lang, phrases in vocs.items()}
check("phrases without the service name",
      {r[0]: sorted(r[1].split(", ")) for r in table(languages, "File")},
      {lang: phrases for lang, phrases in extra.items() if phrases})

# signatures and the offline example
python = page("docs/python.md")
declared = {n.target.id: ast.unparse(n.value) for n in ast.walk(TREE)
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value}
attributes = dict(table(python, "Attribute"))
check("python.md name", attributes["name"], ast.literal_eval(declared["name"]))
check("python.md SERVED_MEDIA", attributes["SERVED_MEDIA"], declared["SERVED_MEDIA"])
for name in ("search", "station_to_release"):
    check(f"signature of {name}", "".join(signature(FUNCS[name]).split()) in "".join(python.split()), True)
tests = ast.parse((ROOT / "test/test_service_name.py").read_text(encoding="utf-8"))
(station,) = [ast.literal_eval(n.value) for n in tests.body
              if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "TSF_JAZZ"]
check("example station", ast.literal_eval(re.search(r"^station = (\{.*?\})$", python, re.S | re.M)[1]), station)
asserted = re.search(r'== \[\("(TSF Jazz)", ([0-9.]+)\)\]', page("test/test_service_name.py"))
check("example output", re.search(r"^# (TSF.*)$", python, re.M)[1], f"{asserted[1]} {asserted[2]}")

for failure in failures:
    print(f"FAIL: {failure}")
print(f"{len(failures)} difference(s)")
sys.exit(1 if failures else 0)
