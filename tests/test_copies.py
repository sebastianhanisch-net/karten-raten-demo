"""Wörtliche Kopien aus der Wurzeldemo: nach Ersetzen von vdi_ durch krt_ gleich dem Original (übersprungen, wenn das Original nicht daneben liegt)."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MODULES = ("games", "tree", "strategy", "cfr", "exact", "kuhn")


@pytest.mark.parametrize("name", MODULES)
def test_copy_is_verbatim_apart_from_the_prefix(name):
    mine = (ROOT / f"krt_{name}.py").read_text(encoding="utf-8").splitlines()
    assert mine[0] == f"# Wörtliche Kopie von verdeckte-information-demo/vdi_{name}.py (nur das Modul-Präfix in den Importen geändert)"
    source = ROOT.parent / "verdeckte-information-demo" / f"vdi_{name}.py"
    if not source.exists():
        pytest.skip("Original liegt nicht im Portfolio-Ordner")
    assert mine[1:] == source.read_text(encoding="utf-8").replace("vdi_", "krt_").splitlines(), "Änderungen gehören ins Original, danach neu kopieren"
