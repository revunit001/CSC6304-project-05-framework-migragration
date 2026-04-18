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
from flask import Flask, jsonify, make_response, request
from flask_cors import CORS

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Hardcoded secret key — for demo / teaching purposes ONLY.
# In production this would come from an environment variable or secrets vault.
# ---------------------------------------------------------------------------
SECRET_KEY = "michael-week5-demo-secret-2026"

# supports_credentials=True is required to allow the browser to send and
# receive cookies on cross-origin requests (GitLab Pages → Sprites.dev).
# When credentials are enabled, origins must be an explicit list — no wildcards.
CORS(app, origins=[
    "http://localhost:5173",                     # Vite dev server
    "https://YOUR-SPRITE-NAME.spriteapp.io",     # your Sprites.dev URL
    "https://YOUR-GITLAB-USERNAME.gitlab.io",    # your GitLab Pages domain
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


if __name__ == "__main__":
    # Must listen on 0.0.0.0:8080 for Sprites.dev HTTP routing.
    # Use port=5000 only if running locally without Sprites.dev.
    app.run(host="0.0.0.0", debug=True, port=8080)
