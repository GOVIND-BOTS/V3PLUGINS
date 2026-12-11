# V3MUSIC External Plugins

This repository contains **external add-on plugins only** for
[GOVIND-BOTS/v3_musicbot](https://github.com/GOVIND-BOTS/v3_musicbot).

The main V3Music repository keeps all of its existing core modules, music
playback, voice-chat, assistant, clone manager, and built-in handlers. Nothing
from the core bot is moved here.

## How it works

At startup, V3Music reads the `plugins/` directory on the configured branch,
downloads each top-level Python file, and calls its `register` function.
A plugin error is logged and does not stop the main bot from starting.

## Add a plugin

Create a Python file directly inside `plugins/`, for example
`plugins/my_plugin.py`:

```python
from pyrogram import filters

def register(app, stream, assistant):
    @app.on_message(filters.command("hello") & filters.private)
    async def hello_command(client, message):
        await message.reply_text("Hello from V3PLUGINS!")
```

The loader also supports `register(app)` and `register(app, stream)`.
The function may be synchronous or asynchronous. Keep each plugin self-contained
and use unique command names to avoid handler conflicts.

Only top-level `.py` files inside `plugins/` are loaded. Files beginning with
an underscore and `__init__.py` are ignored. Files elsewhere in this repository
are not executed.

## Railway configuration

In the **V3Music Railway service** set:

- `PLUGIN_REPO=GOVIND-BOTS/V3PLUGINS`
- `PLUGIN_BRANCH=main`
- `PLUGIN_DIRECTORY=plugins`

These defaults are already built into the loader, so the variables are optional
unless you use a different repository, branch, or folder.

For a private plugin repository, set `PLUGIN_GITHUB_TOKEN` in Railway to a
GitHub token with read-only Contents access to this repository. Never commit
tokens, bot tokens, session strings, or other secrets to this repository.

## Important security note

External plugins are Python code and execute with the same permissions as the
V3Music process. Add only code you trust. Review every change before pushing it.
