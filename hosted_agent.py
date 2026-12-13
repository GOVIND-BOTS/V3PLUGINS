"""Public enrollment-only V3PLUGINS agent; contains no private runtime."""
import json, os, signal, sys, time, urllib.error, urllib.request
from pathlib import Path

def request(url, method, payload=None, key=""):
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Accept": "application/json"}
    if data is not None: headers["Content-Type"] = "application/json"
    if key: headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        detail = exc.read(2048).decode("utf-8", "replace")
        raise RuntimeError("Hosted API HTTP " + str(exc.code) + ": " + detail) from None
    except urllib.error.URLError:
        raise RuntimeError("Could not connect to hosted V3 MUSIC service.") from None

def main():
    base = os.getenv("V3_HOSTED_API_URL", "").strip().rstrip("/")
    if not base.startswith("https://"):
        raise RuntimeError("V3_HOSTED_API_URL must use HTTPS.")
    path = Path(os.getenv("V3_HOSTED_INSTALLATION_FILE", "/data/v3_music_installation.json"))
    path.parent.mkdir(parents=True, exist_ok=True)
    installation = None
    key = os.getenv("V3_HOSTED_INSTALLATION_KEY", "").strip()
    if key:
        installation = {"installation_key": key}
    else:
        try:
            installation = json.loads(path.read_text())
        except (OSError, ValueError):
            pass
    if not installation:
        enrollment_key = os.getenv("V3_HOSTED_ENROLLMENT_KEY", "").strip()
        if not enrollment_key:
            raise RuntimeError("First deployment requires V3_HOSTED_ENROLLMENT_KEY from GOVIND-BOTS.")
        names = ("API_ID", "API_HASH", "BOT_TOKEN", "SESSION_STRING", "OWNER_ID")
        missing = [name for name in names if not os.getenv(name, "").strip()]
        if missing:
            raise RuntimeError("Missing Telegram settings: " + ", ".join(missing))
        payload = {
            "api_id": int(os.environ["API_ID"]),
            "api_hash": os.environ["API_HASH"].strip(),
            "bot_token": os.environ["BOT_TOKEN"].strip(),
            "assistant_session": os.environ["SESSION_STRING"].strip(),
            "owner_id": int(os.environ["OWNER_ID"]),
        }
        result = request(base + "/v1/enroll", "POST", payload, enrollment_key)
        installation = {"tenant_id": result["tenant_id"], "installation_key": result["installation_key"]}
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(installation))
        try: os.chmod(tmp, 0o600)
        except OSError: pass
        tmp.replace(path)
        print("[V3PLUGINS] Hosted enrollment complete: " + installation["tenant_id"], flush=True)
    key = installation["installation_key"]
    stopping = False
    def stop_handler(_sig, _frame):
        nonlocal stopping
        stopping = True
    signal.signal(signal.SIGTERM, stop_handler)
    signal.signal(signal.SIGINT, stop_handler)
    while not stopping:
        try:
            status = request(base + "/v1/status", "GET", key=key)
            print("[V3PLUGINS] Hosted runtime: " + str(status.get("runtime_state", "unknown")), flush=True)
        except Exception as exc:
            print("[V3PLUGINS] Status check failed: " + str(exc), file=sys.stderr, flush=True)
        for _ in range(30):
            if stopping: break
            time.sleep(1)

if __name__ == "__main__":
    main()
