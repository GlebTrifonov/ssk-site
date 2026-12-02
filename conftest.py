import pytest


@pytest.fixture(autouse=True)
def disable_telegram(settings):
    settings.TELEGRAM_BOT_TOKEN = ""


@pytest.fixture(autouse=True)
def disable_storage_hash(settings):
    settings.STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
