"""The phone page (mobile/app.py): share target, results, languages, limits and privacy."""
import io
import re
from pathlib import Path

import warnings

import pytest

with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # Starlette suggests httpx2; httpx works
    from starlette.testclient import TestClient

from src.i18n import UI
from src.rate_limit import limiter

ROOT = Path(__file__).resolve().parents[1]
SCAM = ("You are selected for a remote internship. Pay a registration fee of ₹2,000 to confirm your job. "
        "Send your Aadhaar and bank details immediately.")


@pytest.fixture()
def client():
    from mobile.app import app
    limiter.reset()
    with TestClient(app) as test_client:
        yield test_client
    limiter.reset()


def test_home_page_has_form_manifest_and_strict_headers(client):
    response = client.get("/m/")
    assert response.status_code == 200
    assert 'action="/m/check"' in response.text and 'rel="manifest"' in response.text
    assert "script-src 'self'" in response.headers["content-security-policy"]
    assert response.headers["cache-control"] == "no-store"
    assert client.get("/m", follow_redirects=False).status_code == 308


def test_manifest_declares_an_android_share_target(client):
    data = client.get("/m/manifest.webmanifest").json()
    target = data["share_target"]
    assert target["action"] == "/m/share" and target["method"] == "POST" and target["enctype"] == "multipart/form-data"
    assert set(target["params"]) >= {"title", "text", "url", "files"}
    assert {icon["sizes"] for icon in data["icons"]} >= {"192x192", "512x512"}
    for icon in data["icons"]:
        assert client.get(icon["src"]).status_code == 200
    assert data["scope"] == "/m/" and data["display"] == "standalone"


def test_shared_scam_shows_the_warning_and_the_quoted_words(client):
    response = client.post("/m/share", files={"text": (None, SCAM)})
    assert response.status_code == 200
    assert "verdict--bad" in response.text and "Likely a scam" in response.text
    assert "<mark>Pay a registration fee</mark>" in response.text
    assert "1930" in response.text  # recovery steps for people who already paid
    assert response.headers["cache-control"] == "no-store"


def test_shared_title_text_and_url_are_checked_together(client):
    response = client.post("/m/share", files={"title": (None, "Your account will be suspended"),
                                              "text": (None, "Verify immediately or lose access"),
                                              "url": (None, "http://paypa1-security.xyz/login")})
    assert response.status_code == 200
    assert "paypa1-security.xyz" in response.text
    assert "verdict--bad" in response.text or "verdict--warn" in response.text


def test_normal_message_is_not_flagged(client):
    response = client.post("/m/check", data={"text": "Hi, the sprint review moved to Thursday at 3pm. Agenda attached in the shared drive."})
    assert response.status_code == 200
    assert "verdict--bad" not in response.text


def test_hindi_from_the_form_and_from_the_phone_language(client):
    hindi = client.post("/m/check", data={"text": SCAM, "lang": "hi"})
    assert 'lang="hi"' in hindi.text and UI["Likely a scam"]["Hindi"] in hindi.text
    shared = client.post("/m/share", files={"text": (None, SCAM)}, headers={"Accept-Language": "hi-IN,hi;q=0.9,en;q=0.5"})
    assert UI["Likely a scam"]["Hindi"] in shared.text
    hinglish = client.get("/m/?lang=hinglish")
    assert UI["Is this message a scam?"]["Hinglish"] in hinglish.text
    assert "sg_lang=hinglish" in hinglish.headers["set-cookie"]


def test_language_links_on_a_result_page_go_home(client):
    response = client.get("/m/check?lang=hi", follow_redirects=False)
    assert response.status_code == 303 and response.headers["location"] == "/m/?lang=hi"


def test_empty_share_asks_for_a_message(client):
    response = client.post("/m/share", files={"text": (None, "  ")})
    assert response.status_code == 400 and "Paste a message or choose a screenshot" in response.text


def test_message_text_is_escaped(client):
    response = client.post("/m/check", data={"text": "<script>alert(1)</script> Pay a registration fee now for the job"})
    assert "<script>alert(1)</script>" not in response.text
    assert "&lt;script&gt;" in response.text


def test_unreadable_image_gives_a_clear_error(client):
    response = client.post("/m/share", files={"image": ("shot.png", io.BytesIO(b"not an image"), "image/png")})
    assert response.status_code == 400 and "could not be read as a supported image" in response.text


def test_screenshot_text_is_read_and_checked(client, monkeypatch):
    import src.image_checks
    monkeypatch.setattr(src.image_checks, "extract_image_content",
                        lambda data, language="eng": {"text": SCAM, "qr_destinations": ["http://parking-fine.xyz/pay"], "warnings": []})
    response = client.post("/m/share", files={"image": ("shot.png", io.BytesIO(b"\x89PNG fake"), "image/png")})
    assert response.status_code == 200
    assert "Read from your screenshot" in response.text and "parking-fine.xyz" in response.text
    assert "verdict--bad" in response.text


def test_checks_are_rate_limited(client):
    for _ in range(30):
        assert client.post("/m/check", data={"text": "Lunch at 1?"}).status_code == 200
    blocked = client.post("/m/check", data={"text": "Lunch at 1?"})
    assert blocked.status_code == 429 and "Too many checks" in blocked.text


def test_service_worker_never_caches_results():
    source = (ROOT / "mobile" / "static" / "sw.js").read_text(encoding="utf-8")
    cached = re.search(r"const SHELL = \[(.*?)\]", source).group(1)
    assert "/m/check" not in cached and "/m/share" not in cached


def test_every_phone_page_string_is_translated():
    used = set()
    for path in (ROOT / "mobile" / "templates").glob("*.html"):
        used |= set(re.findall(r'_\("((?:[^"\\]|\\.)*)"', path.read_text(encoding="utf-8")))
    used |= set(re.findall(r'error="([^"]+)"', (ROOT / "mobile" / "app.py").read_text(encoding="utf-8")))
    from mobile.app import SITUATIONS, VERDICTS
    used |= {label for _, label in SITUATIONS} | {text for _, title, action in VERDICTS.values() for text in (title, action)}
    missing = sorted(text for text in used if not (UI.get(text, {}).get("Hindi") and UI.get(text, {}).get("Hinglish")))
    assert not missing, f"Add Hindi and Hinglish text to src/i18n.py for: {missing}"

