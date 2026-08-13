from context_engineering.settings import Settings


def test_settings_reads_openai_values_from_dotenv(tmp_path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        (
            "OPENAI_API_KEY=dotenv-key\n"
            "OPENAI_MODEL=dotenv-model\n"
            "OPENAI_BASEURL=https://gateway.example.test/v1\n"
        ),
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.require_api_key() == "dotenv-key"
    assert settings.openai_model == "dotenv-model"
    assert settings.openai_base_url == "https://gateway.example.test/v1"


def test_settings_has_documented_default_model() -> None:
    settings = Settings(OPENAI_API_KEY="test-key", _env_file=None)

    assert settings.openai_model == "gpt-5.6"


def test_blank_base_url_is_treated_as_unset() -> None:
    settings = Settings(
        OPENAI_API_KEY="test-key",
        OPENAI_BASEURL="   ",
        _env_file=None,
    )

    assert settings.openai_base_url is None
