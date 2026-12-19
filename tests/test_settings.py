"""Settings come from an explicit mapping; these tests never read the real environment."""

import pytest

from agent_lab.settings import Settings, SettingsError

FAKE_MODEL = "fake-model-for-tests"
FAKE_EFFORT = "fake-effort"


def test_settings_from_env_reads_model_and_effort() -> None:
    settings = Settings.from_env({"LAB_MODEL": FAKE_MODEL, "LAB_EFFORT": FAKE_EFFORT})
    assert settings.model == FAKE_MODEL
    assert settings.effort == FAKE_EFFORT


def test_settings_missing_model_names_it() -> None:
    with pytest.raises(SettingsError, match="LAB_MODEL"):
        Settings.from_env({"LAB_EFFORT": FAKE_EFFORT})


def test_settings_missing_effort_names_it() -> None:
    with pytest.raises(SettingsError, match="LAB_EFFORT"):
        Settings.from_env({"LAB_MODEL": FAKE_MODEL})


@pytest.mark.parametrize("blank", ["", "   ", "\t\n"])
@pytest.mark.parametrize("name", ["LAB_MODEL", "LAB_EFFORT"])
def test_settings_blank_value_counts_as_missing(name: str, blank: str) -> None:
    env = {"LAB_MODEL": FAKE_MODEL, "LAB_EFFORT": FAKE_EFFORT, name: blank}
    with pytest.raises(SettingsError, match=name):
        Settings.from_env(env)
