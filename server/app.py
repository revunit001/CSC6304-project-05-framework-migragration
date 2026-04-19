"""
CSC 6304 — Week 5 Demo Flask Server
====================================
Demonstrates a simple JWT-based authorization pattern:

  POST /auth        — accepts a hardcoded secret key, returns a signed JWT
                      in the JSON body AND sets it as an httpOnly cookie
  GET  /data        — protected route; accepts the JWT via either:
                        • Authorization: Bearer <token> header, OR
                        • auth_token httpOnly cookie (sent automatically by browser)

Run locally (same port as Sprites.dev — no confusion):
    pip install -r requirements.txt
    python app.py   # → http://localhost:8080

Deploy to Sprites.dev:
    sprite exec --file server/app.py:/home/sprite/app.py echo "uploaded"
    sprite exec sprite-env services create flask-server \\
      --cmd python --args /home/sprite/app.py

Redeploy after changes:
    sprite exec --file server/app.py:/home/sprite/app.py echo "uploaded" \\
      && sprite exec sprite-env services restart flask-server

Debug inside the Sprite:
    sprite console
    sprite-env services logs flask-server
"""

import datetime
import jwt
import requests
from flask import Flask, jsonify, make_response, request
from flask_cors import CORS

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Hardcoded secret key — for demo / teaching purposes ONLY.
# In production this would come from an environment variable or secrets vault.
# ---------------------------------------------------------------------------
SECRET_KEY = "michael-week5-demo-secret-2026"
TMDB_API_KEY = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJkYTI0ZGQ1ZmZmYWE0MDcxZjgyYmQ1ZGQzNTI0ZTNjNyIsIm5iZiI6MTc3NTg2NzAyNS4yMTIsInN1YiI6IjY5ZDk5NDkxM2Y5NTgwNTE1MmQ5MjViOCIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.0UtniV8FX6022Sjs-UX397KXnfHP-zvWkj6JgE_r074"

# supports_credentials=True is required to allow the browser to send and
# receive cookies on cross-origin requests (GitLab Pages → Sprites.dev).
# When credentials are enabled, origins must be an explicit list — no wildcards.
CORS(app, origins=[
    "http://localhost:5173",                     # Vite dev server
    "https://michael-week5-server-bq2n3.sprites.app",     # your Sprites.dev URL
    "https://project-week-5-33f156.gitlab.io",    # your GitLab Pages domain
], supports_credentials=True)


# ---------------------------------------------------------------------------
# POST /auth
# Body (JSON): { "key": "<secret>" }
# Returns 200 + { "token": "<JWT>" } if the key matches, 401 otherwise.
# Also sets the JWT as an httpOnly cookie so the browser sends it
# automatically on subsequent requests — no JavaScript can read it.
# ---------------------------------------------------------------------------
@app.route("/auth", methods=["POST"])
def auth():
    body = request.get_json(silent=True) or {}
    provided_key = body.get("key", "")

    if provided_key != SECRET_KEY:
        return jsonify({"error": "Invalid secret key"}), 401

    payload = {
        "sub": "demo-user",
        "iat": datetime.datetime.now(datetime.timezone.utc),
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    # Build the response — include the token in the JSON body so the
    # frontend can also store it in memory for the Bearer header approach.
    response = make_response(jsonify({"token": token}), 200)

    # Set the JWT as an httpOnly cookie.
    #   httponly=True  — JavaScript cannot read this cookie (XSS protection)
    #   secure=True    — only sent over HTTPS
    #   samesite='None' — required for cross-origin cookie sending
    #                     (GitLab Pages origin → Sprites.dev origin)
    #   max_age=3600   — matches the 1-hour JWT expiry
    response.set_cookie(
        "auth_token",
        token,
        httponly=True,
        secure=True,
        samesite="None",
        max_age=3600,
    )

    return response


# ---------------------------------------------------------------------------
# GET /data
# Accepts the JWT via EITHER:
#   1. Authorization: Bearer <token> header  (explicit, in-memory token)
#   2. auth_token httpOnly cookie            (automatic, browser-managed)
# Returns 200 + demo data if the JWT is valid, 401 otherwise.
# ---------------------------------------------------------------------------
@app.route("/data", methods=["GET"])
def data():
    # Try the Authorization header first; fall back to the httpOnly cookie.
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[len("Bearer "):]
    else:
        token = request.cookies.get("auth_token")
        if not token:
            return jsonify({"error": "Missing token — provide Authorization header or auth_token cookie"}), 401

    try:
        jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token has expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid token"}), 401

    # --- Demo payload returned to the authenticated caller ---
    demo_data = {
        "message": "You are authenticated!",
        "items": [
            {"id": 1, "title": "I love CSC6403"},
            {"id": 2, "title": "Go Merrimack Warriors!!!!"},
            {"id": 3, "title": "Dogs are better than cats!!!"},
        ],
    }
    return jsonify(demo_data), 200

@app.route("/movies", methods=["GET"])
def movies():
    # Reuse the same JWT protection pattern as /data
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[len("Bearer "):]
    else:
        token = request.cookies.get("auth_token")
        if not token:
            return jsonify({"error": "Missing token — provide Authorization header or auth_token cookie"}), 401

    try:
        jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token has expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid token"}), 401

    query = request.args.get("query", "").strip()
    if not query:
        return jsonify({"error": "Missing query parameter"}), 400

    tmdb_url = "https://api.themoviedb.org/3/search/movie"

    try:
        response = requests.get(
            tmdb_url,
            params={"query": query},
            headers={
                "Authorization": f"Bearer {TMDB_API_KEY}",
                "Accept": "application/json",
            },
            timeout=10,
        )
    except requests.RequestException:
        return jsonify({"error": "Failed to reach TMDB"}), 502

    if not response.ok:
        return jsonify({
            "error": f"TMDB request failed: {response.status_code} {response.reason}"
        }), 502

    data = response.json()
    return jsonify({
        "results": data.get("results", [])
    }), 200

if __name__ == "__main__":
    # Must listen on 0.0.0.0:8080 for Sprites.dev HTTP routing.
    # Use port=5000 only if running locally without Sprites.dev.
    app.run(host="0.0.0.0", debug=True, port=8080)
