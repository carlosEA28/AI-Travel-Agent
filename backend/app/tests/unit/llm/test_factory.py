import importlib
import sys
from types import SimpleNamespace
from unittest.mock import sentinel

import pytest


@pytest.fixture
def factory(monkeypatch):
    # Configuration is instantiated at import time, even when the API is mocked.
    existing_modules = set(sys.modules)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    module = importlib.import_module("src.llm.factory")
    module.get_llm.cache_clear()
    monkeypatch.setattr(
        module,
        "settings",
        SimpleNamespace(
            openai_api_key="test-key",
            openai_model="test-model",
            openai_temperature=0.3,
            openai_timeout=12.0,
            openai_max_retries=2,
        ),
    )
    yield module
    module.get_llm.cache_clear()
    # Do not leave test-only configuration behind for other tests.
    for name in ("src.llm.factory", "src.core.config"):
        if name not in existing_modules:
            sys.modules.pop(name, None)


def test_get_llm_passes_configured_parameters(factory, mocker):
    chat_model = mocker.patch.object(factory, "ChatOpenAI", return_value=sentinel.model)

    assert factory.get_llm() is sentinel.model
    chat_model.assert_called_once_with(
        api_key="test-key",
        model="test-model",
        temperature=0.3,
        timeout=12.0,
        max_retries=2,
    )


def test_get_llm_reuses_cached_instance(factory, mocker):
    chat_model = mocker.patch.object(factory, "ChatOpenAI", return_value=sentinel.model)

    assert factory.get_llm() is factory.get_llm()
    chat_model.assert_called_once()


def test_disable_retries_for_planner(factory, mocker):
    chat_model = mocker.patch.object(factory, "ChatOpenAI")
    factory.get_llm()
    factory.get_llm(max_retries=0)
    assert chat_model.call_args.kwargs["max_retries"] == 0
