from __future__ import annotations

import pytest

from vacuum_service import config


def test_every_limit_the_checks_need_is_present():
    assert config.SWEEPER_RISE_FRACTION > 0
    assert frozenset({"idle", "charging"}) == config.COMPLETED_STATES


def test_plausible_ranges_are_low_high_pairs():
    assert all(low <= high for low, high in config.PLAUSIBLE_RANGES.values())


def test_percentage_ranges_cover_nothing_beyond_the_scale():
    assert config.PLAUSIBLE_RANGES["level_pct"] == (0, 100)


def test_missing_file_explains_that_the_install_is_broken(tmp_path):
    with pytest.raises(config.ConfigError) as error:
        config._load(tmp_path / "absent.toml")

    assert "SVC0010" in str(error.value)


def test_malformed_file_names_the_file_and_the_problem(tmp_path):
    broken = tmp_path / "limits.toml"
    broken.write_text("this is not = = toml", encoding="utf-8")

    with pytest.raises(config.ConfigError) as error:
        config._load(broken)

    assert "not valid TOML" in str(error.value)


def test_missing_section_lists_the_sections_expected():
    with pytest.raises(config.ConfigError) as error:
        config._section({}, "plausible_ranges")

    assert "nominal_hardware_limits" in str(error.value)


def test_missing_limit_says_there_are_no_defaults():
    with pytest.raises(config.ConfigError) as error:
        config._limit({}, "weak_signal_dbm")

    assert "no defaults" in str(error.value)
