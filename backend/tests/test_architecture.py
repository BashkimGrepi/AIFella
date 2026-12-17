from importlib import import_module


def test_core_package_is_importable():
    module = import_module("app.core")

    assert module.__name__ == "app.core"


def test_models_package_is_importable():
    module = import_module("app.modules")

    assert module.__name__ == "app.modules"


def test_db_package_is_importable():
    module = import_module("app.db")

    assert module.__name__ == "app.db"


def test_api_package_is_importable():

    module = import_module("app.api")

    assert module.__name__ == "app.api"
