"""The config file and the CSV agree, and a mismatch is caught early."""

from config_loader import validate_schema


def test_config_matches_the_csv(config, raw_csv):
    assert validate_schema(config, list(raw_csv.columns)) == []


def test_missing_column_is_reported(config, raw_csv):
    target_header = next(c for c in raw_csv.columns if c.strip().lower() == "life expectancy")
    problems = validate_schema(config, [c for c in raw_csv.columns if c != target_header])
    assert any("Target column" in p for p in problems)


def test_thirteen_predictors(config):
    assert len(config.predictor_columns) == 13
    assert config.target_column not in config.predictor_columns


def test_broken_yaml_gives_a_config_error(tmp_path):
    """CR-2026-12-25-3: a YAML syntax error is reported as ConfigError naming the file."""
    import pytest

    from config_loader import ConfigError, load_config

    bad = tmp_path / "broken.yaml"
    bad.write_text("dataset:\n  source_csv: [unclosed\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="broken.yaml"):
        load_config(str(bad))


def test_config_that_is_not_named_settings_gives_a_config_error(tmp_path):
    """CR-2026-12-25-3: a top level that is a list (not named settings) is a ConfigError, not a TypeError."""
    import pytest

    from config_loader import ConfigError, load_config

    bad = tmp_path / "list.yaml"
    bad.write_text("- dataset\n- predictors\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="named settings"):
        load_config(str(bad))
