import pytest

from src.core.config import Settings
from src.voice import worker

LIVEKIT_VALUES = {
    "livekit_url": "wss://synthetic.example",
    "livekit_api_key": "synthetic-livekit-key",
    "livekit_api_secret": "synthetic-livekit-secret",
}


def make_settings(**livekit_overrides):
    return Settings(
        _env_file=None,
        openai_api_key="synthetic-openai-key",
        openai_model="synthetic-model",
        **(LIVEKIT_VALUES | livekit_overrides),
    )


@pytest.mark.parametrize("field", LIVEKIT_VALUES)
@pytest.mark.parametrize("value", [None, "", " \t "])
def test_voice_settings_report_only_the_missing_field(monkeypatch, field, value):
    monkeypatch.setattr(worker, "settings", make_settings(**{field: value}))

    with pytest.raises(ValueError) as error:
        worker.validate_voice_settings()

    message = str(error.value)
    assert field.upper() in message
    for other_field, valid_value in LIVEKIT_VALUES.items():
        if other_field != field:
            assert other_field.upper() not in message
        assert valid_value not in message


def test_voice_settings_report_all_missing_fields(monkeypatch):
    monkeypatch.setattr(
        worker,
        "settings",
        make_settings(livekit_url=None, livekit_api_key="", livekit_api_secret=" "),
    )

    with pytest.raises(ValueError) as error:
        worker.validate_voice_settings()

    assert all(field.upper() in str(error.value) for field in LIVEKIT_VALUES)


def test_voice_settings_accept_all_present_values(monkeypatch):
    monkeypatch.setattr(worker, "settings", make_settings())
    worker.validate_voice_settings()
