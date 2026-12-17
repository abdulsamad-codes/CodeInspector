import pytest

from codeinspector.settings import Settings, SettingsError, load_settings


def write(tmp_path, text):
    (tmp_path / "codeinspector.toml").write_text(text, encoding="utf-8")
    return tmp_path


def test_defaults_without_a_file(tmp_path):
    assert load_settings(tmp_path) == Settings()


def test_reads_limits_and_disabled_rules(tmp_path):
    folder = write(tmp_path, 'max_depth = 3\ndisabled = ["recursion"]\n')

    settings = load_settings(folder)

    assert settings.max_depth == 3
    assert settings.disabled == {"recursion"}


@pytest.mark.parametrize(
    "text, word",
    [
        ("max_lnes = 3", "max_lnes"),
        ("max_depth = 0", "max_depth"),
        ("max_depth = true", "max_depth"),
        ('disabled = ["nope"]', "nope"),
        ('disabled = "recursion"', "disabled"),
        ("max_depth =", "codeinspector.toml"),
    ],
)
def test_rejects_invalid_settings(tmp_path, text, word):
    with pytest.raises(SettingsError, match=word):
        load_settings(write(tmp_path, text))
