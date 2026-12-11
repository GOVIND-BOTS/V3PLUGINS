# V3PLUGINS — V3Music Deployment

This is the **public Railway deployment/launcher repository** for V3Music.
The actual bot source (music, voice chat, assistant, clone manager, handlers,
and built-in modules) stays in the separate
[private core repository](https://github.com/GOVIND-BOTS/v3_musicbot).

## Architecture

1. Railway deploys this public `V3PLUGINS` repository.
2. At container startup, `launcher.py` securely fetches the private
   `GOVIND-BOTS/v3_musicbot` source using a Railway-only GitHub token.
3. The launcher installs the private core's `requirements.txt` and starts
   its original `bot.py`.
4. The private core's optional plugin loader reads trusted add-ons from this
   repository's `plugins/` folder.

No private core source or GitHub token is committed to this repository.

## Railway setup

Connect the Railway service to **GOVIND-BOTS/V3PLUGINS**, branch `main`.
Keep all existing V3Music environment variables (API_ID, API_HASH, BOT_TOKEN,
MONGO_DB_URI, SESSION_STRING, and any other settings) in the same Railway
service.

Add these variables:

- `V3MUSIC_GITHUB_TOKEN`: GitHub fine-grained PAT with **Contents: Read-only**
  access to only `GOVIND-BOTS/v3_musicbot`.
- `V3MUSIC_REPOSITORY=GOVIND-BOTS/v3_musicbot`
- `V3MUSIC_BRANCH=main`

The token must be stored only in Railway Variables. Never add it to source,
README, plugin files, or commit history.

Optional external-plugin settings (the core loader defaults to these values):

- `PLUGIN_REPO=GOVIND-BOTS/V3PLUGINS`
- `PLUGIN_BRANCH=main`
- `PLUGIN_DIRECTORY=plugins`

## Add an external plugin

Add a top-level Python file under `plugins/` and expose a `register` function:

```python
from pyrogram import filters

def register(app, stream, assistant):
    @app.on_message(filters.command("hello") & filters.private)
    async def hello_command(client, message):
        await message.reply_text("Hello from V3PLUGINS!")
```

The register function may also accept fewer arguments and may be synchronous
or asynchronous. External plugins execute with the bot's permissions, so add
only code you trust and review it before pushing.

## Important

Making the core repository private protects its GitHub source from public
browsing and cloning. The deployment token is a secret; anyone with access to
the Railway service's variables or runtime can potentially access the deployed
source. Restrict Railway project access as well.
