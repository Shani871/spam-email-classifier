"""SpamGuard on a phone: a small, fast page that Android lists in its share menu.

Someone long-presses a WhatsApp or SMS message, taps Share, picks SpamGuard, and sees the
result. The page is server-rendered, works without JavaScript, and saves nothing: no account,
no database, no message text in logs or URLs (shared text arrives in a POST body).

Run locally:  .venv/bin/python -m uvicorn mobile.app:app --port 8502
Then open http://localhost:8502/m/
"""
import contextlib
import json
import os
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from src.i18n import translate
from src.multilingual import get_localized_recovery_steps, localize_evidence_item
from src.rate_limit import RateLimitExceeded, limiter
from src.email_content import domain_from_url

HERE = Path(__file__).resolve().parent
PREFIX = "/m"
MAX_TEXT = 20_000          # characters checked from one message
MAX_IMAGE = 10 * 1024 * 1024
APP_URL = os.environ.get("SPAMGUARD_PUBLIC_URL", "").rstrip("/") or "/"

# Language codes used in links and the form; values are the app's language names.
LANGS = {"en": "English", "hi": "Hindi", "hinglish": "Hinglish"}
LANG_NAMES = {"en": "English", "hi": "हिन्दी", "hinglish": "Hinglish"}

# The same plain-language verdicts as the main app (src/ui_shared.VERDICTS), without Streamlit.
VERDICTS = {
    "High risk": ("bad", "Likely a scam", "Don't click links, reply, pay, or share codes or passwords."),
    "Needs verification": ("warn", "Check before you act", "Confirm with the sender using a phone number or website you already trust."),
    "No strong warning found": ("ok", "No warning signs found", "It looks normal. Stay careful with links and payment requests as usual."),
    "Unable to assess": ("info", "Not enough to go on", "Add more of the message, or the sender's address, and check again."),
}
SITUATIONS = [
    ("Only received the message", "I only received it"),
    ("Clicked a link", "I clicked a link"),
    ("Shared a password or OTP", "I shared a password or code"),
    ("Sent money or payment details", "I sent money or card details"),
]

templates = Environment(loader=FileSystemLoader(HERE / "templates"), autoescape=select_autoescape(["html"]))

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
                               "form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def pick_language(request: Request, form=None) -> str:
    """Form field, then ?lang=, then the saved cookie, then the phone's language."""
    for value in ((form or {}).get("lang"), request.query_params.get("lang"), request.cookies.get("sg_lang")):
        if value in LANGS:
            return value
    accept = request.headers.get("accept-language", "").lower()
    return "hi" if re.match(r"\s*hi\b", accept) else "en"


def client_key(request: Request) -> str:
    if os.environ.get("SPAMGUARD_TRUST_PROXY") == "1":
        forwarded = request.headers.get("x-forwarded-for", "")
        if forwarded:
            return "ip:" + forwarded.split(",")[0].strip()
    return "ip:" + (request.client.host if request.client else "unknown")


def page(name: str, request: Request, lang: str, status: int = 200, **context) -> HTMLResponse:
    language = LANGS[lang]
    html = templates.get_template(name).render(
        _=lambda text, **values: translate(text, language, **values),
        lang=lang, html_lang="hi" if lang == "hi" else "en", langs=LANG_NAMES, prefix=PREFIX, app_url=APP_URL, **context)
    response = HTMLResponse(html, status_code=status, headers={**SECURITY_HEADERS, "Cache-Control": "no-store"})
    if request.query_params.get("lang") in LANGS:
        response.set_cookie("sg_lang", lang, max_age=365 * 86400, samesite="lax", secure=request.url.scheme == "https",
                            httponly=True, path=PREFIX)
    return response


def marked(sentence: str, excerpt: str):
    """(before, match, after) so the template can highlight the words behind a warning."""
    sentence = (sentence or excerpt or "").strip()
    position = sentence.lower().find((excerpt or "").lower()) if excerpt else -1
    if position < 0:
        return sentence, "", ""
    return sentence[:position], sentence[position:position + len(excerpt)], sentence[position + len(excerpt):]


def build_result(text: str, language: str) -> dict:
    from src.scam_assistant import check_message
    result = check_message(text)
    kind, title, action = VERDICTS.get(result["assessment"], VERDICTS["Unable to assess"])
    signs = []
    for item in result["evidence"]:
        local = localize_evidence_item(item, language)
        signs.append({"title": local["title"], "advice": local.get("advice", ""),
                      "quote": marked(item.get("sentence", ""), item.get("excerpt", ""))})
    links = []
    for url in result.get("report", {}).get("url_forensics", {}).get("urls", []):
        domain = url.get("domain") or domain_from_url(url.get("url", ""))
        if domain and domain not in links:
            links.append(domain)
    return {"kind": kind, "title": title, "action": action, "score": result.get("score"),
            "summary": result.get("localized_summaries", {}).get(language, result["summary"]),
            "signs": signs, "links": links[:8],
            "steps": [(label, get_localized_recovery_steps(stage, language)) for stage, label in SITUATIONS]}


async def home(request: Request):
    return page("home.html", request, pick_language(request))


async def check(request: Request):
    """The form on the home page and Android's share sheet both post here."""
    try:
        form = await request.form(max_files=1, max_fields=8, max_part_size=MAX_IMAGE + 1024)
    except Exception:
        return page("home.html", request, pick_language(request), status=400, error="That file is too large. Choose an image smaller than 10 MB.")
    lang = pick_language(request, form)
    language = LANGS[lang]
    parts = [str(form.get(name) or "").strip() for name in ("title", "text", "url")]
    text = "\n".join(dict.fromkeys(p for p in parts if p))[:MAX_TEXT]
    image = form.get("image")
    read_from_image = ""
    try:
        limiter.hit("check", client_key(request))
        if image is not None and getattr(image, "filename", ""):
            limiter.hit("image_check", client_key(request))
            data = await image.read(MAX_IMAGE + 1)
            if data:
                from src.image_checks import extract_image_content
                extracted = await run_in_threadpool(extract_image_content, data, "eng+hin" if lang == "hi" else "eng")
                read_from_image = "\n".join([extracted.get("text", ""), *extracted.get("qr_destinations", [])]).strip()
                text = "\n".join(p for p in (text, read_from_image) if p)[:MAX_TEXT]
    except RateLimitExceeded as error:
        return page("home.html", request, lang, status=429, error="Too many checks. Try again in {seconds} seconds.",
                    error_values={"seconds": error.retry_after})
    except ValueError as error:
        return page("home.html", request, lang, status=400, error=str(error))
    finally:
        await form.close()
    if not text.strip():
        return page("home.html", request, lang, status=400, error="Paste a message or choose a screenshot to check.")
    result = await run_in_threadpool(build_result, text, language)
    return page("result.html", request, lang, result=result, message=text, read_from_image=read_from_image)


async def manifest(request: Request):
    data = {
        "name": "SpamGuard scam checker", "short_name": "SpamGuard",
        "description": "Share a message to SpamGuard to see whether it looks like a scam.",
        "id": f"{PREFIX}/", "start_url": f"{PREFIX}/", "scope": f"{PREFIX}/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": "#1d4ed8", "lang": "en",
        "icons": [
            {"src": f"{PREFIX}/static/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": f"{PREFIX}/static/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": f"{PREFIX}/static/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        # Android lists SpamGuard in its share menu once the page is installed.
        "share_target": {
            "action": f"{PREFIX}/share", "method": "POST", "enctype": "multipart/form-data",
            "params": {"title": "title", "text": "text", "url": "url",
                       "files": [{"name": "image", "accept": ["image/png", "image/jpeg", "image/webp"]}]},
        },
    }
    return Response(json.dumps(data, ensure_ascii=False), media_type="application/manifest+json",
                    headers={"Cache-Control": "public, max-age=3600"})


async def service_worker(request: Request):
    body = (HERE / "static" / "sw.js").read_text(encoding="utf-8")
    return Response(body, media_type="text/javascript",
                    headers={"Service-Worker-Allowed": f"{PREFIX}/", "Cache-Control": "no-cache"})


async def offline(request: Request):
    return page("offline.html", request, pick_language(request))


async def back_home(request: Request):
    lang = request.query_params.get("lang")
    return RedirectResponse(f"{PREFIX}/" + (f"?lang={lang}" if lang in LANGS else ""), status_code=303)


async def health(request: Request):
    return PlainTextResponse("ok")


@contextlib.asynccontextmanager
async def lifespan(app):
    """Load the models once at start-up so the first shared message isn't slow."""
    try:
        await run_in_threadpool(build_result, "Warm-up message for the checker.", "English")
    except Exception:
        pass
    yield


routes = [
    Route(PREFIX, lambda request: RedirectResponse(f"{PREFIX}/", status_code=308)),
    Mount(PREFIX, routes=[
        Route("/", home),
        Route("/check", check, methods=["POST"]),
        Route("/share", check, methods=["POST"]),
        # Language links on a result page point at /check; send them home instead of a 405.
        Route("/check", back_home, methods=["GET"]),
        Route("/share", back_home, methods=["GET"]),
        Route("/offline", offline),
        Route("/manifest.webmanifest", manifest),
        Route("/sw.js", service_worker),
        Route("/health", health),
        Mount("/static", StaticFiles(directory=HERE / "static"), name="static"),
    ]),
    Route("/", lambda request: RedirectResponse(f"{PREFIX}/", status_code=307)),
]

app = Starlette(routes=routes, lifespan=lifespan)
