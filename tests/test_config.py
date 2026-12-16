import pytest

from rag.config import ConfigError, load_settings

KEYS = ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY", "EMBED_BASE_URL", "EMBED_MODEL")
SECRET = "sk-test-secret-123"


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in KEYS:
        monkeypatch.delenv(key, raising=False)


def write_env(tmp_path, **overrides):
    values = {
        "LLM_BASE_URL": "http://llm.example:8080/v1",
        "LLM_MODEL": "chat-model",
        "LLM_API_KEY": SECRET,
        "EMBED_BASE_URL": "http://ollama.example:11434",
    }
    values.update(overrides)
    path = tmp_path / ".env"
    path.write_text("".join(f"{k}={v}\n" for k, v in values.items() if v is not None))
    return path


def test_loads_complete_file_with_default_embed_model(tmp_path):
    s = load_settings(write_env(tmp_path))
    assert s.llm_model == "chat-model"
    assert s.embed_model == "nomic-embed-text"
    assert s.chat_temperature == 0
    assert s.chat_timeout == 120


def test_missing_variables_are_named(tmp_path):
    path = write_env(tmp_path, LLM_MODEL=None, EMBED_BASE_URL=None)
    with pytest.raises(ConfigError) as exc:
        load_settings(path)
    assert "LLM_MODEL" in str(exc.value)
    assert "EMBED_BASE_URL" in str(exc.value)
    assert "LLM_BASE_URL" not in str(exc.value)


def test_missing_file_reports_all_required(tmp_path):
    with pytest.raises(ConfigError) as exc:
        load_settings(tmp_path / "nope.env")
    for key in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY", "EMBED_BASE_URL"):
        assert key in str(exc.value)


def test_llm_url_must_end_in_v1(tmp_path):
    with pytest.raises(ConfigError, match="LLM_BASE_URL must end in /v1"):
        load_settings(write_env(tmp_path, LLM_BASE_URL="http://llm.example:8080"))


def test_embed_url_must_not_end_in_v1(tmp_path):
    with pytest.raises(ConfigError, match="EMBED_BASE_URL must not end in /v1"):
        load_settings(write_env(tmp_path, EMBED_BASE_URL="http://ollama.example:11434/v1"))


def test_trailing_slash_is_stripped(tmp_path):
    s = load_settings(write_env(tmp_path, LLM_BASE_URL="http://llm.example:8080/v1/"))
    assert s.llm_base_url.endswith("/v1")


def test_environment_overrides_file(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "from-env")
    assert load_settings(write_env(tmp_path)).llm_model == "from-env"


def test_api_key_never_leaks(tmp_path):
    s = load_settings(write_env(tmp_path))
    assert SECRET not in repr(s)
    assert SECRET not in s.masked_api_key
    with pytest.raises(ConfigError) as exc:
        load_settings(write_env(tmp_path, LLM_BASE_URL="http://llm.example:8080"))
    assert SECRET not in str(exc.value)
