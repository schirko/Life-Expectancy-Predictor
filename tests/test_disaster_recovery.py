"""The disaster-recovery document stays complete and current (milestone 26).

These fail when a change adds an analysis script or a notebook without naming it in
docs/Disaster-Recovery.md, when the document's "Last reviewed at milestone" falls
behind the build log, or when the committed source data no longer matches the
checksums the document gives."""

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DR = (ROOT / "docs" / "Disaster-Recovery.md").read_text(encoding="utf-8")


def test_every_analysis_script_is_in_the_recovery_steps():
    for script in sorted((ROOT / "analysis").glob("*.py")):
        if script.name == "__init__.py":
            continue
        assert f"analysis.{script.stem}" in DR, f"analysis/{script.name} is not in Disaster-Recovery.md"
    for script in [
        "train_model.py",
        "tune_hyperparameters.py",
        "site_build.build_site",
        "site_build.presentation_charts",
    ]:
        assert script in DR, f"{script} is not in Disaster-Recovery.md"


def test_every_notebook_is_in_the_recovery_steps():
    for nb in sorted((ROOT / "notebooks").glob("*.ipynb")):
        assert nb.name in DR, f"notebooks/{nb.name} is not in Disaster-Recovery.md"


def test_recovery_doc_reviewed_at_latest_milestone():
    doc = (ROOT / "docs" / "DOCUMENTATION.md").read_text(encoding="utf-8")
    latest = max(int(n) for n in re.findall(r"^\| (\d+)\. ", doc, flags=re.M))
    reviewed = int(re.search(r"Last reviewed at milestone: (\d+)", DR).group(1))
    assert reviewed >= latest, (
        f"Build log reaches milestone {latest} but Disaster-Recovery.md was last "
        f"reviewed at {reviewed}: update it and bump the number"
    )


def test_committed_source_data_matches_documented_checksums():
    for rel in ["data/Life_Expectancy_WHO_Data.csv", "data/external/BattleDeaths_v26_1_conf.csv"]:
        row = next(line for line in DR.splitlines() if line.startswith(f"| `{rel}`"))
        expected = re.findall(r"`([0-9a-f]{64})`", row)[0]
        actual = hashlib.sha256((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        assert actual == expected, f"{rel} has changed since Disaster-Recovery.md recorded it"


def test_redistribution_restricted_data_is_not_tracked():
    """EM-DAT's terms forbid redistributing its data; it must stay out of git."""
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/external/emdat_*.xlsx" in ignore
    assert "data/external/outside_data_by_country_year.csv" in ignore
