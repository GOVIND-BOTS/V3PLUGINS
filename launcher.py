"""Railway entrypoint for the private V3Music core repository.

Required Railway variable:
    V3MUSIC_GITHUB_TOKEN - fine-grained token with read-only Contents access
                           to GOVIND-BOTS/v3_musicbot.
"""
import base64
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORE_DIR = ROOT / "private_v3music"
REPOSITORY = os.getenv("V3MUSIC_REPOSITORY", "GOVIND-BOTS/v3_musicbot").strip()
BRANCH = os.getenv("V3MUSIC_BRANCH", "main").strip() or "main"


def run(command, *, cwd=None, env=None):
    subprocess.run(command, cwd=cwd, env=env, check=True)


def fetch_private_core():
    token = os.getenv("V3MUSIC_GITHUB_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "V3MUSIC_GITHUB_TOKEN is missing. Add a GitHub fine-grained token "
            "with read-only Contents access to the private v3_musicbot repository."
        )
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
    print(f"[V3PLUGINS] Fetching private core {REPOSITORY}@{BRANCH}", flush=True)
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
        raise RuntimeError("Private V3Music repository has no requirements.txt.")
    print("[V3PLUGINS] Installing private core dependencies...", flush=True)
    run([
        sys.executable, "-m", "pip", "install", "--no-cache-dir",
        "-r", str(requirements),
    ])

    # PyTgCalls may pull the legacy "pyrogram" distribution. It shares the
    # same import namespace and can overwrite PyrogramMod's extended API.
    # Match the private core Dockerfile's final package ordering exactly.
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
        raise RuntimeError("Private V3Music repository has no bot.py.")
    print("[V3PLUGINS] Starting V3Music core...", flush=True)
    os.chdir(CORE_DIR)
    os.execv(sys.executable, [sys.executable, "bot.py"])


if __name__ == "__main__":
    # Hosted mode is enrollment-only and never downloads private source.
    if os.getenv("V3_HOSTED_API_URL", "").strip():
        from hosted_agent import main as hosted_main
        hosted_main()
    else:
        # Preserve existing single-tenant deployments during migration.
        fetch_private_core()
        install_core_requirements()
        start_core()
