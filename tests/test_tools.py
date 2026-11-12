"""Unit tests for the Veille plugin. The network is mocked."""

import io
import json
import urllib.error

import hermes_plugin_veille as plugin
import pytest
from hermes_plugin_veille import _client


class FakeContext:
    def __init__(self, settings=None):
        self.settings = settings or {}
        self.providers, self.tools = [], {}

    def get_config(self, key, default=None):
        return self.settings.get(key, default)

    def register_web_search_provider(self, provider):
        self.providers.append(provider)

    def register_tool(self, name, toolset, schema, handler, check_fn=None, **kwargs):
        self.tools[name] = {"toolset": toolset, "schema": schema, "handler": handler, "check_fn": check_fn}


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class Calls(list):
    """Records each request and answers it with the payload given to respond()."""

    def __init__(self, monkeypatch):
        super().__init__()
        self.monkeypatch = monkeypatch

    def respond(self, payload):
        def urlopen(request, timeout):
            self.append({"request": request, "timeout": timeout})
            return FakeResponse(json.dumps(payload).encode())

        self.monkeypatch.setattr(_client.urllib.request, "urlopen", urlopen)

    def fail(self, status, body):
        def urlopen(request, timeout):
            self.append({"request": request, "timeout": timeout})
            raise urllib.error.HTTPError(request.full_url, status, "error", {}, io.BytesIO(json.dumps(body).encode()))

        self.monkeypatch.setattr(_client.urllib.request, "urlopen", urlopen)

    def unreachable(self):
        def urlopen(request, timeout):
            raise urllib.error.URLError("down")

        self.monkeypatch.setattr(_client.urllib.request, "urlopen", urlopen)


@pytest.fixture
def calls(monkeypatch):
    return Calls(monkeypatch)


@pytest.fixture
def api_key(monkeypatch):
    monkeypatch.setattr(_client, "get_secret", lambda name, default=None: "test-key" if name == _client.KEY_ENV else default)


@pytest.fixture
def no_key(monkeypatch):
    monkeypatch.setattr(_client, "get_secret", lambda name, default=None: default)


def query(request):
    return dict(_client.urllib.parse.parse_qsl(_client.urllib.parse.urlsplit(request.full_url).query))


def assert_auth(request):
    assert request.get_header("User-agent").startswith("hermes-plugin-veille/")
    assert request.get_header("X-api-key") == "test-key"


def tools():
    ctx = FakeContext()
    plugin.register(ctx)
    return ctx.tools


def run(name, args):
    return json.loads(tools()[name]["handler"](args, task_id="t1"))


def test_register_declares_every_tool():
    registered = tools()
    assert sorted(registered) == sorted(['veille_check_email', 'veille_qualify_email', 'veille_check_domain', 'veille_check_ip', 'veille_check_phone', 'veille_check_vat', 'veille_check_iban', 'veille_exchange_rates', 'veille_usage'])
    for name, tool in registered.items():
        assert tool["toolset"] == "veille"
        assert tool["schema"]["name"] == name
        assert tool["schema"]["parameters"]["type"] == "object"


def test_tools_hidden_without_key(no_key):
    assert all(tool["check_fn"]() is False for tool in tools().values())


def test_tools_shown_with_key(api_key):
    assert all(tool["check_fn"]() is True for tool in tools().values())


def test_missing_key_returns_an_error(no_key, calls):
    assert "VEILLE_API_KEY" in run('veille_check_email', {'email': 'john@example.com'})["error"]
    assert calls == []


def test_missing_required_argument(api_key, calls):
    assert "required" in run('veille_check_email', {})["error"]
    assert calls == []


@pytest.mark.parametrize("name,args,url", [('veille_check_email', {'email': 'john@example.com'}, 'https://api.veille.io/v1/intelligence/email?query=john%40example.com'), ('veille_check_domain', {'domain': 'example.com'}, 'https://api.veille.io/v1/intelligence/domain?query=example.com'), ('veille_check_ip', {'ip': '8.8.8.8'}, 'https://api.veille.io/v1/intelligence/ip?query=8.8.8.8'), ('veille_check_phone', {'phone': '+33612345678'}, 'https://api.veille.io/v1/intelligence/phone?query=%2B33612345678'), ('veille_check_vat', {'vat_number': 'FR40303265045'}, 'https://api.veille.io/v1/vat?query=FR40303265045'), ('veille_check_iban', {'iban': 'FR7630006000011234567890189'}, 'https://api.veille.io/v1/vat/iban?query=FR7630006000011234567890189'), ('veille_qualify_email', {'email': 'john@example.com'}, 'https://api.veille.io/v1/intelligence/emailq?query=john%40example.com'), ('veille_exchange_rates', {'base': 'USD', 'symbols': 'EUR,GBP'}, 'https://api.veille.io/v1/vat/rates?base=USD&symbols=EUR%2CGBP'), ('veille_exchange_rates', {}, 'https://api.veille.io/v1/vat/rates'), ('veille_usage', {}, 'https://api.veille.io/v1/usage')])
def test_each_tool_calls_its_endpoint(api_key, calls, name, args, url):
    calls.respond({"ok": True})
    assert run(name, args) == {"ok": True}
    request = calls[0]["request"]
    assert request.full_url == url
    assert request.get_method() == "GET"
    assert_auth(request)


def test_api_error_message_is_returned(api_key, calls):
    calls.fail(400, {'error': 'Invalid query'})
    assert run('veille_check_email', {'email': 'john@example.com'}) == {"error": "Veille: Invalid query"}


def test_network_error(api_key, calls):
    calls.unreachable()
    assert run('veille_check_email', {'email': 'john@example.com'}) == {"error": "Veille: could not reach the API"}


def test_manifest_lists_every_tool():
    from pathlib import Path

    manifest = (Path(__file__).resolve().parents[1] / "plugin.yaml").read_text()
    listed = {line.strip()[2:] for line in manifest.splitlines() if line.strip().startswith("- veille_")}
    assert listed == set(tools())
