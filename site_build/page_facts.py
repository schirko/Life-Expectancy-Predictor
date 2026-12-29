"""Facts the project page, its charts and the deck quote, computed from the data and saved results.

CR-2026-12-25-7 (code review, 2026-12-25): the page said Somalia had no data for three inputs
when the saved results say four, and a few other numbers were typed by hand. Every such number
now comes from here, so a retrain or a new test can't leave the page behind (coding baseline
item 10; business rule BR-12). The deck is hand-built slides, so its numbers are pinned to these
facts by tests/test_site_build.py instead.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from analysis.external_data import conflict_table, who_countries  # noqa: E402
from config_loader import load_config  # noqa: E402
from data_prep import _clean_column_names  # noqa: E402

NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
HEAVY_CONFLICT_DEATHS = 1000  # battle deaths in a country-year that count as heavy conflict (notebook 08)


def count_tests() -> int:
    """The number of tests pytest collects (parametrized cases included)."""
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout
    found = re.search(r"(\d+) tests? collected", out)
    if not found:
        raise SystemExit("Could not count the tests (pytest --collect-only printed no total).")
    return int(found.group(1))


def page_facts(with_test_count: bool = True) -> dict:
    config = load_config(str(ROOT / "config" / "who_life_expectancy.yaml"), base_dir=str(ROOT))
    raw = _clean_column_names(pd.read_csv(config.source_csv), config)
    raw = raw[raw[config.target_column].notnull()]
    zeros = raw[raw["Pct_Expenditure"] == 0]

    diag = json.loads((ROOT / "model" / "diagnostics.json").read_text(encoding="utf-8"))
    hardest = diag["group_cv"]["hard_cases"]["hardest"][0]

    oof = pd.read_csv(ROOT / "notebooks" / "oof_predictions.csv")
    conflict = conflict_table(who_countries(config))
    joined = oof.merge(conflict, on=["Country", "Year"], how="left").fillna({"battle_deaths": 0})

    facts = {
        "n_countries": int(raw[config.group_column].nunique()),
        "n_rows": len(raw),
        "zeros_pct_expenditure": len(zeros),
        "zeros_2015": int((zeros["Year"] == 2015).sum()),
        "n_holdout_rows": len(diag["residuals"]["y_test"]),
        "hardest_country": hardest["group"],
        "hardest_empty_inputs": int(hardest["empty_predictors"]),
        "heavy_conflict_years": int((joined["battle_deaths"] >= HEAVY_CONFLICT_DEATHS).sum()),
    }
    facts["hardest_empty_word"] = NUMBER_WORDS.get(facts["hardest_empty_inputs"], str(facts["hardest_empty_inputs"]))
    if with_test_count:
        facts["n_tests"] = count_tests()
    return facts
