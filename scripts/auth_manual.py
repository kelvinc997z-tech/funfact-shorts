"""Login tanpa browser di mesin ini (untuk server/cloud).
Langkah 1: python auth_manual.py url        -> cetak link login
Langkah 2: python auth_manual.py finish URL -> tukar URL redirect jadi token.json
"""
import json
import sys

from google_auth_oauthlib.flow import Flow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/youtube.force-ssl",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]
REDIRECT = "http://localhost:8080/"
STATE_FILE = ".auth_state.json"


def make_flow(**kw):
    return Flow.from_client_secrets_file("client_secret.json", SCOPES, redirect_uri=REDIRECT, **kw)


if sys.argv[1] == "url":
    flow = make_flow(autogenerate_code_verifier=True)
    url, state = flow.authorization_url(access_type="offline", prompt="consent")
    json.dump({"state": state, "verifier": flow.code_verifier}, open(STATE_FILE, "w"))
    print(url)
else:
    s = json.load(open(STATE_FILE))
    flow = make_flow(state=s["state"], code_verifier=s["verifier"])
    import os
    os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"  # redirect ke http://localhost
    flow.fetch_token(authorization_response=sys.argv[2])
    open("token.json", "w").write(flow.credentials.to_json())
    os.chmod("token.json", 0o600)
    os.remove(STATE_FILE)
    print("Login berhasil, token tersimpan di token.json")
