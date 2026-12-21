from flask import Flask

from shop_smart import create_app


def test_create_app_returns_flask_application() -> None:
    assert isinstance(create_app(), Flask)
