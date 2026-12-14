"""Weather and search with fakes. These do NOT prove the live APIs work."""
from types import SimpleNamespace

import groq
import httpx
import pytest

from services import search_service

PLACE = {"name": "Hyderabad", "latitude": 17.4, "longitude": 78.5, "country": "India"}
FORECAST = {"current": {"temperature_2m": 25.0}, "current_units": {"temperature_2m": "C"}}


def fake_http(monkeypatch, handler):
    real = httpx.AsyncClient
    monkeypatch.setattr(
        httpx, "AsyncClient",
        lambda **kw: real(transport=httpx.MockTransport(handler), **kw),
    )


def test_weather_success(call, monkeypatch):
    def handler(request):
        if "geocoding" in request.url.host:
            return httpx.Response(200, json={"results": [PLACE]})
        return httpx.Response(200, json=FORECAST)

    fake_http(monkeypatch, handler)
    result = call("get_weather", {"city": "Hyderabad"})
    assert not result.is_error
    assert result.structured_content["current"]["temperature_2m"] == 25.0


@pytest.mark.parametrize("response, message", [
    (httpx.Response(200, json={}), "City not found"),
    (httpx.Response(500), "unavailable"),
    (httpx.Response(200, text="not json"), "unavailable"),
])
def test_weather_failures(call, monkeypatch, response, message):
    fake_http(monkeypatch, lambda request: response)
    result = call("get_weather", {"city": "Nowhere"})
    assert result.is_error
    assert message in result.content[0].text


def test_weather_short_name(call):
    assert call("get_weather", {"city": "a"}).is_error


def fake_groq(monkeypatch, answer=None, error=None):
    async def create(**kwargs):
        if error:
            raise error
        message = SimpleNamespace(content=answer)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    class Fake:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=create))

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

    monkeypatch.setenv("GROQ_API_KEY", "fake-key")
    monkeypatch.setattr(search_service, "AsyncGroq", Fake)


def test_search_success(call, monkeypatch):
    fake_groq(monkeypatch, answer="result list")
    result = call("search_web", {"query": "mcp"})
    assert result.structured_content == {"query": "mcp", "results": "result list"}


@pytest.mark.parametrize("error_class, message", [
    (groq.AuthenticationError, "rejected the API key"),
    (groq.RateLimitError, "rate limit"),
    (groq.GroqError, "Search failed"),
])
def test_search_api_errors(call, monkeypatch, error_class, message):
    fake_groq(monkeypatch, error=error_class.__new__(error_class))
    result = call("search_web", {"query": "mcp"})
    assert result.is_error
    assert message in result.content[0].text


def test_search_empty_answer(call, monkeypatch):
    fake_groq(monkeypatch, answer="")
    assert call("search_web", {"query": "mcp"}).is_error


def test_search_without_key(call):
    assert "GROQ_API_KEY" in call("search_web", {"query": "mcp"}).content[0].text


@pytest.mark.parametrize("query", ["a", "x" * 301])
def test_search_query_length(call, query):
    assert call("search_web", {"query": query}).is_error