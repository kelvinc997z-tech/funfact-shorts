"""Login sekali ke akun YouTube dan simpan token (refresh token) ke token.json.

Jalankan di KOMPUTER KAMU SENDIRI (butuh browser):
    python auth.py --client-secret client_secret.json
"""
import argparse
import json

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/youtube.force-ssl",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--client-secret", default="client_secret.json")
    p.add_argument("--out", default="token.json")
    args = p.parse_args()

    flow = InstalledAppFlow.from_client_secrets_file(args.client_secret, SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")

    with open(args.out, "w") as f:
        f.write(creds.to_json())
    print(f"Token tersimpan di {args.out}")
    print("Untuk GitHub Actions / server, simpan 3 nilai ini sebagai secret:")
    print("  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (ada di dalam token.json)")


if __name__ == "__main__":
    main()
