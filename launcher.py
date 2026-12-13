"""Railway entrypoint for V3PLUGINS.

Customer deployments download a versioned core bundle from this public
repository's Releases and do not need a GitHub token. The maintainer can keep
using V3MUSIC_GITHUB_TOKEN for direct private-repository cloning.
"""
import base64
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
CORE_DIR = ROOT / "private_v3music"
REPOSITORY = os.getenv("V3MUSIC_REPOSITORY", "GOVIND-BOTS/v3_musicbot").strip()
BRANCH = os.getenv("V3MUSIC_BRANCH", "main").strip() or "main"
PUBLIC_CORE_URL = (
    "https://github.com/GOVIND-BOTS/V3PLUGINS/"
    "releases/download/v3music-core/v3music-core.zip"
)


def run(command, *, cwd=None, env=None):
    subprocess.run(command, cwd=cwd, env=env, check=True)


def _replace_core_from_archive(archive_path):
    staging = Path(tempfile.mkdtemp(prefix="v3music-core-", dir=str(ROOT)))
    try:
        with zipfile.ZipFile(archive_path) as archive:
            for member in archive.infolist():
                name = PurePosixPath(member.filename)
                if name.is_absolute() or ".." in name.parts:
                    raise RuntimeError("Core bundle contains an unsafe archive path.")
            archive.extractall(staging)

        extracted = staging / "private_v3music"
        if not (extracted / "bot.py").is_file() or not (extracted / "requirements.txt").is_file():
            raise RuntimeError("Downloaded core bundle is incomplete (bot.py/requirements.txt missing).")

        backup = ROOT / "private_v3music.previous"
        if backup.exists():
            shutil.rmtree(backup)
        if CORE_DIR.exists():
            CORE_DIR.rename(backup)
        try:
            extracted.rename(CORE_DIR)
        except Exception:
            if backup.exists() and not CORE_DIR.exists():
                backup.rename(CORE_DIR)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def fetch_public_core_bundle():
    print("[V3PLUGINS] No GitHub token found; downloading the published V3Music core bundle.", flush=True)
    with tempfile.NamedTemporaryFile(prefix="v3music-core-", suffix=".zip", dir=str(ROOT), delete=False) as temp:
        archive_path = Path(temp.name)
    try:
        request = urllib.request.Request(
            PUBLIC_CORE_URL,
            headers={"User-Agent": "V3PLUGINS-Core-Installer/1.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=180) as response, archive_path.open("wb") as output:
                shutil.copyfileobj(response, output)
        except Exception as exc:
            raise RuntimeError(
                "Could not download the V3Music core bundle. The maintainer must "
                "publish it from GitHub Actions (Actions > Publish private V3Music core)."
            ) from exc
        if archive_path.stat().st_size < 1024:
            raise RuntimeError("Downloaded V3Music core bundle is unexpectedly small.")
        _replace_core_from_archive(archive_path)
        print("[V3PLUGINS] Public core bundle downloaded and extracted.", flush=True)
    finally:
        archive_path.unlink(missing_ok=True)


def fetch_private_core():
    token = os.getenv("V3MUSIC_GITHUB_TOKEN", "").strip()
    if not token:
        fetch_public_core_bundle()
        return
    if "/" not in REPOSITORY:
        raise RuntimeError("V3MUSIC_REPOSITORY must use OWNER/REPOSITORY format.")

    if CORE_DIR.exists():
        shutil.rmtree(CORE_DIR)

    credentials = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    git_env = os.environ.copy()
    git_env.update({
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
        "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {credentials}",
        "GIT_TERMINAL_PROMPT": "0",
    })

    url = f"https://github.com/{REPOSITORY}.git"
    print(f"[V3PLUGINS] Fetching private core {REPOSITORY}@{BRANCH} using maintainer token.", flush=True)
    run(
        ["git", "clone", "--depth", "1", "--branch", BRANCH, url, str(CORE_DIR)],
        env=git_env,
    )
    print("[V3PLUGINS] Private core fetched successfully.", flush=True)
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=CORE_DIR, text=True
    ).strip()
    print(f"[V3PLUGINS] PRIVATE CORE COMMIT: {commit}", flush=True)


def install_core_requirements():
    requirements = CORE_DIR / "requirements.txt"
    if not requirements.is_file():
        raise RuntimeError("V3Music core bundle has no requirements.txt.")
    print("[V3PLUGINS] Installing V3Music core dependencies...", flush=True)
    run([
        sys.executable, "-m", "pip", "install", "--no-cache-dir",
        "-r", str(requirements),
    ])

    # PyTgCalls may pull the legacy "pyrogram" distribution. It shares the
    # same import namespace and can overwrite PyrogramMod's extended API.
    print("[V3PLUGINS] Replacing conflicting Pyrogram with PyrogramMod 2.4.1...", flush=True)
    run([sys.executable, "-m", "pip", "uninstall", "-y", "pyrogram"])
    run([
        sys.executable, "-m", "pip", "install", "--no-cache-dir",
        "--force-reinstall", "--no-deps", "pyrogrammod==2.4.1",
    ])

    print("[V3PLUGINS] Verifying runtime packages and PyrogramMod APIs...", flush=True)
    run([
        sys.executable, "-c",
        "import importlib.metadata as m; "
        "import yt_dlp, pyrogram; "
        "from pathlib import Path; "
        "from pyrogram.types import KeyboardButtonStyle, InlineKeyboardButton; "
        "from pyrogram.raw.functions.phone import CreateConferenceCall; "
        "print('Pyrogram version:', pyrogram.__version__); "
        "print('yt-dlp version:', yt_dlp.version.__version__); "
        "print('yt-dlp-getpot-wpc:', m.version('yt-dlp-getpot-wpc')); "
        "print('youtube.py exists:', Path('youtube.py').is_file()); "
        "print('KeyboardButtonStyle:', KeyboardButtonStyle); "
        "print('CreateConferenceCall: OK')",
    ])


def start_core():
    bot_file = CORE_DIR / "bot.py"
    if not bot_file.is_file():
        raise RuntimeError("V3Music core bundle has no bot.py.")
    print("[V3PLUGINS] Starting V3Music core...", flush=True)
    os.chdir(CORE_DIR)
    os.execv(sys.executable, [sys.executable, "bot.py"])


if __name__ == "__main__":
    # Keep the opt-in hosted-agent mode untouched for existing installations.
    if os.getenv("V3_HOSTED_API_URL", "").strip():
        from hosted_agent import main as hosted_main
        hosted_main()
    else:
        fetch_private_core()
        install_core_requirements()
        start_core()
