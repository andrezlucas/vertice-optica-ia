import asyncio

from backend.app import gemini_client


def test_post_generate_content_uses_ipv4_transport(monkeypatch) -> None:
    transport = object()
    captured: dict[str, object] = {}

    def create_transport(*, local_address: str) -> object:
        captured["local_address"] = local_address
        return transport

    class FakeResponse:
        status_code = 200

        @staticmethod
        def json() -> dict[str, bool]:
            return {"ok": True}

    class FakeAsyncClient:
        def __init__(self, *, timeout: float, transport: object) -> None:
            captured["client_transport"] = transport

        async def __aenter__(self) -> "FakeAsyncClient":
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def post(self, *args: object, **kwargs: object) -> FakeResponse:
            return FakeResponse()

    monkeypatch.setattr(gemini_client.httpx, "AsyncHTTPTransport", create_transport)
    monkeypatch.setattr(gemini_client.httpx, "AsyncClient", FakeAsyncClient)

    client = gemini_client.GeminiClient(api_key="test-key", model="test-model")
    response = asyncio.run(client._post_generate_content({}))

    assert response == {"ok": True}
    assert captured == {
        "local_address": "0.0.0.0",
        "client_transport": transport,
    }
