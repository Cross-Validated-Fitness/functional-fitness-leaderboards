from unittest.mock import MagicMock, patch

import pytest
import requests

from fflb.base import BaseClient


@pytest.fixture
def client():
    return BaseClient(
        base_url="https://example.test",
        request_delay_seconds=0,
        max_retries=2,
        backoff_base_seconds=0,
        timeout_seconds=5,
    )


class TestIsRateLimitedResponse:
    def test_status_429(self, client):
        response = MagicMock(status_code=429)
        assert client._is_rate_limited_response(response, {}) is True

    def test_dict_payload_message(self, client):
        response = MagicMock(status_code=200)
        assert (
            client._is_rate_limited_response(response, {"error": "Too frequent requests"})
            is True
        )

    def test_string_payload_message(self, client):
        response = MagicMock(status_code=200)
        assert client._is_rate_limited_response(response, "slow down please") is True

    def test_normal_response(self, client):
        response = MagicMock(status_code=200)
        assert client._is_rate_limited_response(response, {"ok": True}) is False


class TestRequestJson:
    def test_rejects_unsupported_method(self, client):
        with pytest.raises(ValueError, match="GET' or 'POST"):
            client._request_json("/x", method="PUT")

    def test_rejects_data_on_get(self, client):
        with pytest.raises(ValueError, match="data="):
            client._request_json("/x", data={"a": 1})

    def test_get_returns_json_payload(self, client):
        response = MagicMock()
        response.status_code = 200
        response.json.return_value = {"ok": True}
        response.raise_for_status.return_value = None

        with patch("fflb.base.requests.get", return_value=response) as get:
            result = client._request_json("/path", params={"q": 1})

        assert result == {"ok": True}
        get.assert_called_once_with(
            "https://example.test/path",
            params={"q": 1},
            headers=None,
            timeout=5,
        )

    def test_falls_back_to_text_when_json_fails(self, client):
        response = MagicMock()
        response.status_code = 200
        response.json.side_effect = requests.exceptions.JSONDecodeError("msg", "doc", 0)
        response.text = "<html>ok</html>"
        response.raise_for_status.return_value = None

        with patch("fflb.base.requests.get", return_value=response):
            result = client._request_json("/path")

        assert result == "<html>ok</html>"

    def test_retries_on_rate_limit_then_succeeds(self, client):
        limited = MagicMock()
        limited.status_code = 429
        limited.json.return_value = {"error": "rate limit"}

        ok = MagicMock()
        ok.status_code = 200
        ok.json.return_value = {"ok": True}
        ok.raise_for_status.return_value = None

        with (
            patch("fflb.base.requests.get", side_effect=[limited, ok]) as get,
            patch("fflb.base.time.sleep") as sleep,
        ):
            result = client._request_json("/path")

        assert result == {"ok": True}
        assert get.call_count == 2
        sleep.assert_called()
