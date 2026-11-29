"""Tests for Studio Settings and Configuration."""

import pytest

from studio_core.settings import Settings


def test_settings_default_values() -> None:
    settings = Settings(
        supabase_url="http://localhost:54321",
        database_url="postgresql://test:test@localhost:5432/test",
    )
    assert settings.supabase_url == "http://localhost:54321"
    assert settings.database_url == "postgresql://test:test@localhost:5432/test"
    assert settings.storage_bucket == "media"
    assert settings.max_active_jobs_per_workspace == 5
    assert settings.environment == "local"


def test_settings_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STORAGE_BUCKET", "custom-bucket")
    monkeypatch.setenv("ENVIRONMENT", "staging")
    monkeypatch.setenv("MAX_ACTIVE_JOBS_PER_WORKSPACE", "10")

    settings = Settings()
    assert settings.storage_bucket == "custom-bucket"
    assert settings.environment == "staging"
    assert settings.max_active_jobs_per_workspace == 10


def test_settings_regex_web_origins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REGEX_WEB_ORIGINS", r"^https://.*\.vercel\.app$")

    settings = Settings()
    assert settings.regex_web_origins == r"^https://.*\.vercel\.app$"


def test_settings_reads_publishable_and_secret_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_test")
    monkeypatch.setenv("SUPABASE_SECRET_KEY", "sb_secret_test")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert settings.supabase_publishable_key == "sb_publishable_test"
    assert settings.supabase_secret_key == "sb_secret_test"


def test_settings_accepts_legacy_key_names(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUPABASE_PUBLISHABLE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_SECRET_KEY", raising=False)
    monkeypatch.setenv("SUPABASE_ANON_KEY", "legacy-anon-key")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "legacy-service-role-key")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert settings.supabase_publishable_key == "legacy-anon-key"
    assert settings.supabase_secret_key == "legacy-service-role-key"
