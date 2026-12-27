from flask import Flask
from backend.app.models.url import URL
from backend.app.services.url_service import get_effective_base_url


def test_short_domain_preserves_codes_and_aliases():
    app = Flask(__name__)
    with app.test_request_context(base_url="https://api.example.org"):
        assert get_effective_base_url() == "https://api.example.org"
        app.config["SHORT_LINK_ORIGIN"] = "https://sniply.link/"
        link = URL(short_code="DBaeRkk")
        assert link.to_dict(get_effective_base_url())["short_url"] == "https://sniply.link/DBaeRkk"
        link.custom_alias = "hello"
        assert link.to_dict(get_effective_base_url())["short_url"] == "https://sniply.link/hello"
