import os
import sys
from pathlib import Path

# Ensure server root is on sys.path (needed when imported from api/index.py on Vercel)
ROOT = str(Path(__file__).resolve().parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core import handle_api_request, init_db

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, X-API-Key",
}

try:
    from flask import Flask, Response, request  # type: ignore

    app = Flask(__name__)

    @app.route("/", defaults={"subpath": ""}, methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    @app.route("/<path:subpath>", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    def catch_all(subpath):
        path = "/" + subpath if subpath else "/"
        qs = request.query_string.decode("utf-8", errors="ignore")
        body = request.get_data() or b""
        status, ctype, payload = handle_api_request(
            method=request.method,
            path=path,
            query_string=qs,
            body_bytes=body,
            headers=dict(request.headers),
        )
        resp = Response(payload, status=status, mimetype=ctype.split(";")[0])
        resp.headers["Content-Type"] = ctype
        for k, v in CORS_HEADERS.items():
            resp.headers[k] = v
        return resp

except ImportError:
    # Pure Python WSGI fallback so the server runs locally with zero pip installs.
    def app(environ, start_response):
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "/") or "/"
        qs = environ.get("QUERY_STRING", "")
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
        except ValueError:
            length = 0
        body = environ["wsgi.input"].read(length) if length > 0 else b""
        headers = {}
        for k, v in environ.items():
            if k.startswith("HTTP_"):
                headers[k[5:].replace("_", "-").lower()] = v
            elif k in ("CONTENT_TYPE", "CONTENT_LENGTH"):
                headers[k.replace("_", "-").lower()] = v

        status_code, ctype, payload = handle_api_request(
            method=method,
            path=path,
            query_string=qs,
            body_bytes=body,
            headers=headers,
        )
        reasons = {200: "OK", 201: "Created", 204: "No Content", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 409: "Conflict", 500: "Internal Server Error"}
        status_str = f"{status_code} {reasons.get(status_code, 'OK')}"
        resp_headers = [("Content-Type", ctype), ("Content-Length", str(len(payload)))] + list(CORS_HEADERS.items())
        start_response(status_str, resp_headers)
        return [payload]


if __name__ == "__main__":
    init_db()
    port = int(os.getenv("PORT", "5000"))
    host = os.getenv("HOST", "0.0.0.0")
    print(f"SAI INFOTECH Billing Cloud Server running on http://127.0.0.1:{port}")
    if hasattr(app, "run"):
        app.run(host=host, port=port, debug=False)
    else:
        from wsgiref.simple_server import make_server
        with make_server(host, port, app) as httpd:
            httpd.serve_forever()
