"""Outlier clipping learns its limits from training rows only (milestone 16)."""

import numpy as np
from scipy.stats.mstats import winsorize

from data_prep import FoldWinsorizer, fold_winsorizer, winsorize_df
from train_model import rf_pipeline


def test_matches_the_old_method_on_all_rows(config, clean_df):
    """Fitted on all rows, the new clipper gives exactly the old scipy result."""
    old = winsorize_df(clean_df, config)[config.predictor_columns].values
    new = fold_winsorizer(config).fit_transform(clean_df[config.predictor_columns].values)
    assert np.nanmax(np.abs(old - new)) == 0.0


def test_test_rows_do_not_move_the_limits(config, clean_df):
    """CR-2026-12-25-5: fitted on a training split, the pipeline's clip limits equal limits learned
    from the training rows alone, and differ from limits learned on all rows. So the held-out
    rows can't shape them."""
    from sklearn.model_selection import GroupShuffleSplit

    x = clean_df[config.predictor_columns].values
    y = clean_df[config.target_column].values
    groups = clean_df[config.group_column].values
    train, _test = next(GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=0).split(x, y, groups))

    pipe = rf_pipeline(config, n_estimators=5, random_state=0).fit(x[train], y[train])
    fitted = pipe.steps[0][1]
    train_only = fold_winsorizer(config).fit(x[train])
    all_rows = fold_winsorizer(config).fit(x)

    assert np.array_equal(fitted.lower_, train_only.lower_) and np.array_equal(fitted.upper_, train_only.upper_)
    assert not (np.array_equal(fitted.lower_, all_rows.lower_) and np.array_equal(fitted.upper_, all_rows.upper_))


def test_extreme_test_values_are_clipped_to_the_training_limits():
    """Held-out values far outside the training range are clipped to the training limits."""
    rng = np.random.default_rng(0)
    train = rng.normal(size=(200, 1))
    test = rng.normal(size=(50, 1))
    clipper = FoldWinsorizer(limits=[(0.05, 0.05)]).fit(train)
    clipped = clipper.transform(test * 100)
    assert clipped.min() >= clipper.lower_[0] and clipped.max() <= clipper.upper_[0]


def test_lower_limit_matches_scipy_definition():
    x = np.arange(100, dtype=float).reshape(-1, 1)
    clipper = FoldWinsorizer(limits=[(0.1, 0.0)]).fit(x)
    expected = np.asarray(winsorize(x[:, 0], limits=(0.1, 0.0)))
    assert np.array_equal(clipper.transform(x)[:, 0], expected)


def test_clipping_is_the_first_pipeline_step(config):
    pipe = rf_pipeline(config, n_estimators=5, random_state=0)
    assert isinstance(pipe.steps[0][1], FoldWinsorizer)
