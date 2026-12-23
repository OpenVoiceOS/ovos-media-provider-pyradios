"""The dependency floors exclude the releases that this package cannot use."""
import tomllib
from pathlib import Path

import pytest
from packaging.requirements import Requirement

PYPROJECT = Path(__file__).parents[1] / "pyproject.toml"


def _declared():
    lines = tomllib.loads(PYPROJECT.read_text())["project"]["dependencies"]
    return {r.name: r.specifier for r in map(Requirement, lines)}


@pytest.mark.parametrize("name, release", [
    # has no templates.media_provider module
    ("ovos-plugin-manager", "2.7.0a1"),
    # has no Signals.as_query, which the suite uses
    ("mediavocab", "1.0.1a1"),
    # imports pkg_resources, which a new environment does not have
    ("pyradios", "2.1.0"),
])
def test_the_floor_excludes_a_release_that_does_not_work(name, release):
    assert not _declared()[name].contains(release, prereleases=True)


def test_ovos_utils_is_declared():
    # the package imports ovos_utils.log
    assert "ovos-utils" in _declared()
