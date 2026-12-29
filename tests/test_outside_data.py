"""The outside-data check names the country-years it can't match (CR-2026-12-25-4)."""

import pandas as pd
import pytest

from analysis.outside_data_check import check_outside_coverage


def test_missing_outside_data_names_the_rows():
    df = pd.DataFrame(
        {
            "Country": ["Chad", "Peru", "Fiji"],
            "Year": [2001, 2002, 2003],
            "battle_deaths": [0.0, None, 5.0],
            "epidemic_events": [1.0, 2.0, None],
        }
    )
    with pytest.raises(SystemExit, match=r"2 WHO country-years .*Peru 2002, Fiji 2003"):
        check_outside_coverage(df, ["battle_deaths", "epidemic_events"])


def test_complete_outside_data_passes():
    df = pd.DataFrame({"Country": ["Chad"], "Year": [2001], "battle_deaths": [0.0]})
    check_outside_coverage(df, ["battle_deaths"])
