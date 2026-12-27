import json
import re

import pytest
from fastapi.testclient import TestClient

from app import guides as library
from app import main
from app.main import GUIDES, app

HEADERS = {"accept": "application/json, text/event-stream", "mcp-protocol-version": "2025-11-25"}


@pytest.fixture(scope="module")
def client():
    with TestClient(app, base_url="http://localhost:8000") as test_client:
        yield test_client


def rpc(client, method, params, **headers):
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    return client.post("/api/mcp", json=body, headers=HEADERS | headers)


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("My VPN connects but websites don't open", "vpn-connects-no-websites"),
        ("vpn login failed", "vpn-will-not-connect"),
        ("DNS_PROBE_FINISHED_NXDOMAIN", "dns-not-working"),
        ("the IPsec tunnel to our office is down", "ipsec-tunnel-down"),
        ("My IP address starts with 169.254", "no-valid-ip"),
        ("Wi-Fi connected but no internet", "wifi-no-internet"),
        ("video calls freeze on wifi", "slow-wifi"),
        ("I clicked a strange link", "suspicious-email"),
    ],
)
def test_search_puts_the_right_guide_first(question, expected):
    assert library.search(GUIDES, question)[0].id == expected


@pytest.mark.parametrize("question", ["", "how do I bake bread", "help me please"])
def test_search_finds_nothing_for_other_questions(question):
    assert library.search(GUIDES, question) == []


def test_a_guide_without_a_header_names_the_file(tmp_path):
    (tmp_path / "broken.md").write_text("no header", encoding="utf-8")
    with pytest.raises(ValueError, match="broken.md"):
        library.load(tmp_path)


def test_every_guide_has_a_page_and_a_link(client):
    home = client.get("/").text
    for guide in GUIDES.values():
        assert f'href="/guides/{guide.id}"' in home
        assert client.get(f"/guides/{guide.id}").status_code == 200


def test_the_chat_script_comes_from_this_site(client):
    script = re.search(r'<script src="([^"]+)"', client.get("/").text).group(1)
    assert script.startswith("/static/")
    assert client.get(script).status_code == 200


def test_unknown_guide_page_is_404(client):
    assert client.get("/guides/nope").status_code == 404


def test_mcp_lists_two_read_only_tools(client):
    tools = rpc(client, "tools/list", {}).json()["result"]["tools"]
    assert {tool["name"] for tool in tools} == {"search_guides", "get_guide"}
    assert all(tool["annotations"]["readOnlyHint"] for tool in tools)


def test_mcp_searches_then_reads_a_guide(client):
    found = rpc(client, "tools/call", {"name": "search_guides", "arguments": {"query": "vpn websites"}})
    first = json.loads(found.json()["result"]["content"][0]["text"])[0]
    assert first["id"] == "vpn-connects-no-websites"
    guide = rpc(client, "tools/call", {"name": "get_guide", "arguments": {"guide_id": first["id"]}})
    assert "nslookup" in guide.json()["result"]["content"][0]["text"]


@pytest.mark.parametrize("bad_id", ["nope", "../app/main"])
def test_mcp_reports_an_unknown_guide(client, bad_id):
    answer = rpc(client, "tools/call", {"name": "get_guide", "arguments": {"guide_id": bad_id}})
    result = answer.json()["result"]
    assert result["isError"] is True
    assert "Call search_guides" in result["content"][0]["text"]


def test_mcp_refuses_another_website(client):
    assert rpc(client, "tools/list", {}, origin="https://evil.example").status_code == 403


def test_the_site_key_reaches_the_page_and_the_proof_file(client, monkeypatch):
    monkeypatch.setattr(main, "SITE_KEY", "")
    assert "data-site-key" not in client.get("/").text
    assert client.get("/.well-known/tensorpass-site.txt").status_code == 404
    monkeypatch.setattr(main, "SITE_KEY", "tpk_test")
    assert 'data-site-key="tpk_test"' in client.get("/").text
    assert client.get("/.well-known/tensorpass-site.txt").text == "tensorpass-key=tpk_test\n"
