"""Signing in to an MCP server in the browser (the authorization part of modelcontextprotocol.io: OAuth 2.1 with PKCE).

begin() asks the server where its sign-in is, registers Mehteran there as a new app (RFC 7591), and gives the address of the sign-in page. The
page sends the browser back to a small listener on 127.0.0.1 that lives only for this one sign-in; its code is changed into the tokens,
and finish(tokens) keeps them (connections.py). refresh() gets a new access token.

What protects the user's account:
- The addresses come from the server and are not trusted: https and a public address only (urlfetch's opener: no proxy, no redirect, each
  resolved address is checked), limits for size and time. A server on this computer may only name addresses on this computer.
- The metadata must be about this server (its "resource") and about the sign-in service that it names (its "issuer"), and the service must
  support PKCE with S256. The answer must carry the "state" of this sign-in, which is used once, and the right "iss" when there is one.
- The tokens go to the token address and to the server alone. No error text shows an answer of the service.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import html
import http.client
import json
import re
import secrets
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlencode, urlsplit

from . import i18n, mcp_client, urlfetch
from .engine import RunError
from .i18n import t

SECONDS = 600         # for the user to sign in
STEP_SECONDS = 15
ASK_SECONDS = 30      # for one whole answer, also from a service that sends one byte at a time
ANSWER_BYTES = 512 * 1024
MAX_FLOWS = 5
CLIENT = "Mehteran"
METHODS = ("none", "client_secret_post", "client_secret_basic")
_lock = threading.Lock()
_flows: dict[str, Flow] = {}


class Failed(Exception):
    """The sign-in cannot go on. again: the service refused the kept sign-in; the user signs in again."""

    def __init__(self, detail: str, again: bool = False) -> None:
        super().__init__(detail)
        self.again = again


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _address(url, local: bool) -> str:
    """An address that the service named, checked. local: the MCP server is on this computer."""
    try:
        parts = urlsplit(url if isinstance(url, str) else "")
        host = parts.hostname
    except ValueError:
        host = None
    if not host or len(url) > 2000 or "@" in parts.netloc or parts.fragment or re.search(r"[\s\x00-\x1f]", url) or parts.scheme != ("http" if local else "https") \
            or (local and host not in ("127.0.0.1", "localhost", "::1")):
        raise Failed("it named an address that is not allowed")
    return url


def _ask(*args) -> tuple[int, dict]:
    """_answer(), or Failed after ASK_SECONDS. The limit of a socket holds only for each piece that arrives, so a thread does the work."""
    found: list = []

    def work():
        try:
            found.append(_answer(*args))
        except Exception as e:  # noqa: BLE001 - raised below, where it was asked
            found.append(e)
    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(ASK_SECONDS)
    if not found:
        raise Failed("it did not answer in time")
    if isinstance(found[0], Exception):
        raise found[0]
    return found[0]


def _answer(url: str, local: bool, data: bytes | None = None, headers: dict | None = None) -> tuple[int, dict]:
    """(the status, the JSON object of the answer)."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect()) if local else urlfetch._opener()
    request = urllib.request.Request(_address(url, local), data=data, headers={"Accept": "application/json", "User-Agent": "mehteran", **(headers or {})})
    try:
        try:
            answer = opener.open(request, timeout=STEP_SECONDS)
        except urllib.error.HTTPError as e:
            answer = e
        with answer:
            body = answer.read(ANSWER_BYTES)
            status = answer.status
    except (OSError, http.client.HTTPException, ValueError, urlfetch.FetchError) as e:
        raise Failed(str(getattr(e, "reason", e))[:200]) from None
    try:
        found = json.loads(body)
    except (ValueError, RecursionError):
        found = {}
    return status, found if isinstance(found, dict) else {}


def _discover(url: str, challenge: str, local: bool) -> tuple[dict, str, str]:
    """(the metadata of the sign-in service, the scope to ask for, the resource) of an MCP server."""
    parts = urlsplit(url)
    origin, path = f"{parts.scheme}://{parts.netloc}", parts.path.rstrip("/")
    named = re.search(r'resource_metadata="?([^",\s]+)', challenge)
    places = [named[1]] if named and urlsplit(named[1]).netloc == parts.netloc else []
    places += [f"{origin}/.well-known/oauth-protected-resource{path}", f"{origin}/.well-known/oauth-protected-resource"]
    about: dict = {}
    for place in dict.fromkeys(places):
        status, about = _ask(place, local)
        if status == 200 and about.get("authorization_servers"):
            break
        about = {}
    resource = about.get("resource") if isinstance(about.get("resource"), str) else ""
    if resource:
        own = urlsplit(resource)
        if (own.scheme, own.netloc) != (parts.scheme, parts.netloc) or not f"{path}/".startswith(own.path.rstrip("/") + "/"):
            raise Failed("its sign-in is for another address")
    servers = about.get("authorization_servers")
    issuer = _address(servers[0] if isinstance(servers, list) and servers else origin, local)
    at = urlsplit(issuer)
    base, inner = f"{at.scheme}://{at.netloc}", at.path.rstrip("/")
    for place in dict.fromkeys((f"{base}/.well-known/oauth-authorization-server{inner}", f"{base}/.well-known/openid-configuration{inner}",
                                f"{base}{inner}/.well-known/openid-configuration")):
        status, service = _ask(place, local)
        if status == 200 and str(service.get("issuer") or "").rstrip("/") == issuer.rstrip("/"):
            break
    else:
        raise Failed("it does not say where to sign in")
    if "S256" not in (service.get("code_challenge_methods_supported") or []):
        raise Failed("its sign-in is not protected as it must be (PKCE)")
    for key in ("authorization_endpoint", "token_endpoint"):
        _address(service.get(key), local)
    asked = re.search(r'scope="([^"]*)"', challenge)
    offered = about.get("scopes_supported") if isinstance(about.get("scopes_supported"), list) else []
    scopes = asked[1].split() if asked else [s for s in offered if isinstance(s, str)]
    if scopes and "offline_access" in (service.get("scopes_supported") or []) and "offline_access" not in scopes:
        scopes.append("offline_access")
    return service, " ".join(scopes)[:2000], resource or f"{origin}{path}"


def _register(service: dict, redirect: str, local: bool) -> dict:
    """{client_id, client_secret, method} of Mehteran as a new app of the service."""
    if not service.get("registration_endpoint"):
        raise Failed("closed")
    offered = service.get("token_endpoint_auth_methods_supported") or ["client_secret_basic"]
    method = next((m for m in METHODS if m in offered), "none")
    status, app = _ask(service["registration_endpoint"], local, json.dumps({
        "client_name": CLIENT, "redirect_uris": [redirect], "grant_types": ["authorization_code", "refresh_token"], "response_types": ["code"],
        "token_endpoint_auth_method": method}).encode(), {"Content-Type": "application/json"})
    if status not in (200, 201) or not isinstance(app.get("client_id"), str):
        raise Failed("closed" if status in (401, 403) else f"it did not register Mehteran (HTTP {status})")
    secret = app.get("client_secret") if isinstance(app.get("client_secret"), str) else ""
    given = app.get("token_endpoint_auth_method")
    return {"client_id": app["client_id"], "client_secret": secret, "method": given if given in METHODS else method if secret else "none"}


def _tokens(oauth: dict, fields: dict) -> dict:
    """oauth with the tokens that the token address gave for `fields`."""
    headers, fields = {"Content-Type": "application/x-www-form-urlencoded"}, {**fields, "resource": oauth["resource"]}
    if oauth["method"] == "client_secret_basic":
        pair = f"{quote(oauth['client_id'], safe='')}:{quote(oauth['client_secret'], safe='')}"
        headers["Authorization"] = "Basic " + base64.b64encode(pair.encode()).decode()
    else:
        fields |= {"client_id": oauth["client_id"], **({"client_secret": oauth["client_secret"]} if oauth["method"] == "client_secret_post" else {})}
    status, found = _ask(oauth["token_endpoint"], oauth["local"], urlencode(fields).encode(), headers)
    access = found.get("access_token")
    if status != 200 or not isinstance(access, str) or not re.fullmatch(r"[!-~]{4,16000}", access) or str(found.get("token_type") or "bearer").lower() != "bearer":
        raise Failed(f"it gave no access (HTTP {status})", again=status in (400, 401))
    seconds, renewed = found.get("expires_in"), found.get("refresh_token")
    seconds = int(seconds) if isinstance(seconds, (int, float)) or isinstance(seconds, str) and seconds.isdigit() else 0
    return {**oauth, "access": access, "refresh": renewed if isinstance(renewed, str) and renewed else oauth.get("refresh", ""),
            "expires": time.time() + seconds if seconds > 0 else 0}


def refresh(oauth: dict) -> dict:
    """oauth with a new access token. Raises Failed."""
    if not oauth.get("refresh"):
        raise Failed("the sign-in ended", again=True)
    return _tokens(oauth, {"grant_type": "refresh_token", "refresh_token": oauth["refresh"]})


class Flow:
    """One sign-in, from the address of its page to the kept tokens."""

    def __init__(self, name: str, url: str, headers: dict, finish) -> None:
        self.id, self.name, self.finish = secrets.token_hex(16), name, finish
        self.state, self.verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(64)
        self.lang, self.lock = i18n.current(), threading.Lock()
        self.outcome: dict | None = None
        self.used = False
        local = urlsplit(url).scheme == "http"
        challenge = _challenge(url, headers)
        service, scope, resource = _discover(url, challenge, local)
        self.issuer, self.says_issuer = service["issuer"], service.get("authorization_response_iss_parameter_supported") is True
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.server.daemon_threads = True
        try:
            self.redirect = f"http://127.0.0.1:{self.server.server_port}/callback"
            self.oauth = {**_register(service, self.redirect, local), "token_endpoint": service["token_endpoint"], "resource": resource, "local": local}
        except BaseException:
            self.server.server_close()
            raise
        page = service["authorization_endpoint"]
        challenge = base64.urlsafe_b64encode(hashlib.sha256(self.verifier.encode()).digest()).rstrip(b"=").decode()
        self.url = page + ("&" if urlsplit(page).query else "?") + urlencode({
            "response_type": "code", "client_id": self.oauth["client_id"], "redirect_uri": self.redirect, "state": self.state,
            "code_challenge": challenge, "code_challenge_method": "S256", "resource": resource, **({"scope": scope} if scope else {})})
        self.timer = threading.Timer(SECONDS, self.end, args=[{"state": "failed", "error": t("signin_late")}])
        self.timer.daemon = True
        self.timer.start()
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True).start()

    def _handler(self):
        flow = self

        class Handler(BaseHTTPRequestHandler):
            timeout = 10

            def do_GET(self):
                i18n.set_request(flow.lang)
                path, _, query = self.path.partition("?")
                code = flow.answer(parse_qs(query, max_num_fields=20)) if path == "/callback" and len(query) < 8000 else None
                text = t("signin_page_done") if code else t("signin_page_failed")
                body = (f'<!doctype html><html lang="{html.escape(flow.lang or "en")}"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                        f'<title>Mehteran</title><body style="font:18px/1.5 system-ui;margin:15vh auto;max-width:32em;padding:0 1em" dir="auto">'
                        f"<p>{html.escape(text)}</p>").encode()
                self.send_response(200 if code else 400)
                for key, value in (("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"),
                                   ("Referrer-Policy", "no-referrer"), ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")):
                    self.send_header(key, value)
                self.end_headers()
                self.wfile.write(body)
                if code:
                    threading.Thread(target=flow.exchange, args=[code], daemon=True).start()

            def log_message(self, *args):  # the address has the code
                pass
        return Handler

    def answer(self, query: dict) -> str | None:
        """The code that the browser brought; None: it is not the answer to this sign-in, or the user refused."""
        one = {key: values[0] for key, values in query.items()}
        if not hmac.compare_digest(one.get("state", "").encode(), self.state.encode()):
            return None  # another page called the address: the sign-in goes on
        with self.lock:
            if self.used:
                return None
            self.used = True
        wrong_issuer = one["iss"] != self.issuer if "iss" in one else self.says_issuer
        if wrong_issuer or not one.get("code"):
            self.end({"state": "failed", "error": t("signin_refused", name=self.name)})
            return None
        return one["code"]

    def exchange(self, code: str) -> None:
        i18n.set_request(self.lang)
        try:
            oauth = _tokens(self.oauth, {"grant_type": "authorization_code", "code": code, "redirect_uri": self.redirect, "code_verifier": self.verifier})
            if self.outcome is None:  # not cancelled meanwhile
                self.end({"state": "done", "result": self.finish(oauth)})
        except Failed as e:
            self.end({"state": "failed", "error": t("signin_failed", name=self.name, detail=str(e))})
        except RunError as e:
            self.end({"state": "failed", "error": str(e)})
        except Exception as e:  # noqa: BLE001 - the window must not wait for ever
            self.end({"state": "failed", "error": t("signin_failed", name=self.name, detail=type(e).__name__)})

    def end(self, outcome: dict) -> None:
        with self.lock:
            if self.outcome is not None:
                return
            self.outcome = outcome
        self.timer.cancel()
        threading.Thread(target=self._close, daemon=True).start()  # shutdown() waits for the request that called this

    def _close(self) -> None:
        time.sleep(0.5)  # the browser still reads its page
        self.server.shutdown()
        self.server.server_close()


def _challenge(url: str, headers: dict) -> str:
    """What the server says when it is asked without a sign-in."""
    try:
        mcp_client.Client({"url": url, "headers": headers, "secrets": list(headers.values())}, STEP_SECONDS).close()
    except mcp_client.McpError as e:
        if e.kind == "auth":
            return e.challenge
        raise Failed(str(e)) from None
    return ""


def begin(name: str, url: str, headers: dict, finish) -> dict:
    """{"id", "url"}: the address of the sign-in page. finish(oauth) keeps the tokens and gives what status() shows as "result"."""
    try:
        flow = Flow(name, url, headers, finish)
    except Failed as e:
        raise RunError([t("signin_closed", name=name) if str(e) == "closed" else t("signin_failed", name=name, detail=str(e))]) from None
    with _lock:
        _flows[flow.id] = flow
        old = [_flows.pop(next(iter(_flows))) for _ in range(len(_flows) - MAX_FLOWS)]
    for one in old:
        one.end({"state": "failed", "error": t("signin_late")})
    return {"id": flow.id, "url": flow.url}


def status(flow_id: str) -> dict:
    """{"state": "waiting"}, {"state": "done", "result"} or {"state": "failed", "error"}."""
    with _lock:
        flow = _flows.get(flow_id)
    return (flow.outcome or {"state": "waiting"}) if flow else {"state": "failed", "error": t("signin_late")}


def cancel(flow_id: str) -> None:
    with _lock:
        flow = _flows.pop(flow_id, None)
    if flow:
        flow.end({"state": "failed", "error": t("signin_late")})
