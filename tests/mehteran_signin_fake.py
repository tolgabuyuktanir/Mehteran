"""A fake MCP server that wants a sign-in in the browser, with its own sign-in service: serve()."""

import base64
import hashlib
import json
import threading
from http.server import ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

from tests import mehteran_mcp_fake as fake


class Handler(fake.Handler):
    def _send(self, code, body=b"", **headers):
        if code == 401:
            headers["WWW_Authenticate"] = f'Bearer resource_metadata="{self.server.base}/.well-known/oauth-protected-resource/mcp", scope="notes"'
        super()._send(code, body, **headers)

    def _json(self, code, data):
        self._send(code, json.dumps(data).encode(), Content_Type="application/json")

    def do_GET(self):
        server, parts = self.server, urlsplit(self.path)
        if parts.path == "/.well-known/oauth-protected-resource/mcp":
            return self._json(200, {"resource": server.url, "authorization_servers": [server.base], **server.about})
        if parts.path == "/.well-known/oauth-authorization-server":
            found = {"issuer": server.base, "authorization_endpoint": server.base + "/authorize", "token_endpoint": server.base + "/token",
                     "registration_endpoint": server.base + "/register", "code_challenge_methods_supported": ["S256"],
                     "token_endpoint_auth_methods_supported": ["client_secret_basic"], "authorization_response_iss_parameter_supported": True, **server.service}
            return self._json(200, {key: value for key, value in found.items() if value is not None})
        if parts.path == "/authorize":  # the user says yes at once
            server.asked = {key: values[0] for key, values in parse_qs(parts.query).items()}
            back = urlencode({"state": server.asked["state"], "iss": server.base, **({"error": "access_denied"} if server.refuse else {"code": "code-1"})})
            return self._send(302, Location=f"{server.asked['redirect_uri']}?{back}")
        self._send(404)

    def do_POST(self):
        server = self.server
        if self.path == "/register":
            server.app = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            return self._json(201, {"client_id": "app 1", "client_secret": "app-secret-1", "token_endpoint_auth_method": "client_secret_basic"})
        if self.path != "/token":
            return super().do_POST()
        given = {key: values[0] for key, values in parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode()).items()}
        server.tokens.append(given)
        right = self.headers.get("Authorization") == "Basic " + base64.b64encode(b"app%201:app-secret-1").decode() and given.get("resource") == server.url
        if given.get("grant_type") == "authorization_code":
            proof = base64.urlsafe_b64encode(hashlib.sha256(given["code_verifier"].encode()).digest()).rstrip(b"=").decode()
            right = right and given["code"] == "code-1" and proof == server.asked["code_challenge"] and given["redirect_uri"] == server.asked["redirect_uri"]
        else:
            right = right and given.get("refresh_token") == server.renew
        if not right or server.closed:
            return self._json(400, {"error": "invalid_grant", "error_description": f"no {given.get('refresh_token')}"})
        server.count += 1
        server.token, server.renew = f"access-{server.count}", f"refresh-{server.count}"
        self._json(200, {"access_token": server.token, "token_type": "Bearer", "expires_in": server.seconds, "refresh_token": server.renew})


def serve():
    """service, about: changes of the metadata; refuse: the user says no; closed: no token any more; .tokens: what the token address got."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    server.modern, server.token, server.session, server.seen = False, "nobody has it", "s1", []
    server.base = f"http://127.0.0.1:{server.server_port}"
    server.url = server.base + "/mcp"
    server.service, server.about, server.refuse, server.closed, server.tokens, server.count, server.renew, server.seconds = {}, {}, False, False, [], 0, "", 3600
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
