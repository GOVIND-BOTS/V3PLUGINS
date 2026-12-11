# V3PLUGINS — V3Music Railway Deployment

This public repository is the Railway deployment/launcher for V3Music. The original bot source (music, voice chat, assistant, clone manager, handlers and built-in modules) stays in the separate private repository:
https://github.com/GOVIND-BOTS/v3_musicbot

## How the connection works

1. Railway deploys this public `V3PLUGINS` repository.
2. `launcher.py` fetches the private `GOVIND-BOTS/v3_musicbot` repository at startup using a GitHub token stored only in Railway Variables.
3. The launcher installs the private core's `requirements.txt` and starts its original `bot.py`.
4. The core's optional plugin loader fetches Python add-ons from this repository's `plugins/` folder.

## Railway deployment

- Connect the Railway service to **GOVIND-BOTS/V3PLUGINS**, branch `main`.
- Use the repository root as the service root directory.
- Keep the existing V3Music environment variables in this same Railway service.
- Railway builds with the included `Dockerfile` and starts `python launcher.py`.

### Required Railway Variables

Add these in Railway → your service → **Variables**. The `.env.example` file in this repository is also provided so Railway can detect and suggest variable names for import. It contains blank placeholders only; it does not contain secrets.

| Variable | Required | What to enter |
|---|---|---|
| `API_ID` | Yes | Telegram API ID from my.telegram.org |
| `API_HASH` | Yes | Telegram API hash from my.telegram.org |
| `BOT_TOKEN` | Yes | Main Telegram bot token from @BotFather |
| `SESSION_STRING` | Yes | Authorized Pyrogram assistant session string |
| `MONGO_DB_URI` | Yes | MongoDB connection URI |
| `OWNER_ID` | Recommended | Main owner's numeric Telegram user ID |
| `V3MUSIC_GITHUB_TOKEN` | Yes | Fine-grained GitHub PAT with Contents: Read-only access to only `GOVIND-BOTS/v3_musicbot` |

### Optional Railway Variables

| Variable | Default / purpose |
|---|---|
| `TAG_SESSION_STRING` | Optional separate user session for personal tagging |
| `REDIS_URL` | Optional Redis connection URL; Redis is disabled when blank |
| `MONGO_DB_NAME` | MongoDB database name; default: `v3_musicbot` |
| `SUDO_USERS` | Comma-separated Telegram numeric user IDs; owner is added automatically |
| `PUBLIC_OWNER_USERNAME` | Public owner username, without `@` |
| `WELCOME_IMAGE` | Welcome image URL |
| `OWNER_WELCOME_IMAGE` | Owner welcome image URL |
| `START_IMAGE` | Start/promo image URL |
| `HELP_IMAGE` | Help image URL; defaults to `START_IMAGE` |
| `SUPPORT_CHAT` | Support chat URL |
| `SUPPORT_CHANNEL` | Support channel URL |
| `BOT_NAME` | Display name; default: `V3 MUSIC` |
| `MAIN_BOT_USERNAME` | Main bot username, without `@` |
| `TRIGGER` | Chatbot trigger word; default: `babu` |
| `CHANNEL_SOURCE` | Public media source channel URL |
| `V3MUSIC_REPOSITORY` | Private core repo; default: `GOVIND-BOTS/v3_musicbot` |
| `V3MUSIC_BRANCH` | Private core branch; default: `main` |
| `PLUGIN_REPO` | External plugin repo; default: `GOVIND-BOTS/V3PLUGINS` |
| `PLUGIN_BRANCH` | Plugin branch; default: `main` |
| `PLUGIN_DIRECTORY` | Plugin folder; default: `plugins` |
| `PLUGIN_GITHUB_TOKEN` | Optional token only if the external plugin repository is private |
| `PLUGIN_TIMEOUT` | Plugin fetch timeout in seconds; default: `25` |

## GitHub token setup

Create a fine-grained personal access token with:
- Repository access: **Only select repositories** → `GOVIND-BOTS/v3_musicbot`
- Repository permissions: **Contents: Read-only**

Add the token as `V3MUSIC_GITHUB_TOKEN` in Railway Variables. Never commit the token to GitHub, `.env.example`, Dockerfile, or README.

## External plugins

Place trusted Python plugin files inside `plugins/`. Each plugin must expose a `register` function, for example:

```python
from pyrogram import filters

def register(app, stream, assistant):
    @app.on_message(filters.command("hello") & filters.private)
    async def hello_command(client, message):
        await message.reply_text("Hello from V3PLUGINS!")
```

Plugins execute with the bot's permissions. Review code before adding it.

## Important notes

- `railway.json` configures the service build/deploy behavior; Railway does **not** import service environment variables from that file.
- Railway detects `.env.example` at the repository root and can suggest its variable names in the Variables tab. You must enter the actual values yourself.
- Keep every secret in Railway Variables. Do not put real tokens, API hashes, session strings, or database credentials in GitHub.
- Making the core repository private prevents public GitHub browsing/cloning, but anyone with sufficient Railway runtime/project access may still access the deployed source. Restrict Railway access too.
- Verify the first deployment logs after setting all required variables. A successful GitHub fetch does not by itself prove the Telegram bot has started.
- Railway currently marks legacy `railway.json` Config-as-Code as deprecated; for an existing service it remains supported until the announced 2027-01-01 cutoff. Check Railway's current migration guidance before creating a new service.

Official docs:
- https://docs.railway.com/variables
- https://docs.railway.com/config-as-code
