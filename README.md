<!-- V3PLUGINS documentation -->
<div align="center">

# ⚡ V3PLUGINS
### The deployment gateway for **V3 MUSIC**

**One bot. Multiple deployment platforms. Your choice.**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org/)
[![License](https://img.shields.io/badge/Deploy-Your%20Way-8A2BE2?style=for-the-badge)](#-deployment-guides)

**Maintained by [GOVIND-BOTS](https://github.com/GOVIND-BOTS)**

[Repository](https://github.com/GOVIND-BOTS/V3PLUGINS) · [Telegram](https://t.me/ADISHAV3MUSICBOT)

</div>

---

## ✨ About

### Hosted deployment (private core stays on GOVIND-BOTS servers)

V3PLUGINS now supports an opt-in hosted-agent mode. When `V3_HOSTED_API_URL` is set, the public launcher runs only `hosted_agent.py`: it submits the deployer's own Telegram credentials to the GOVIND-BOTS control plane over HTTPS and displays tenant status. It does **not** clone, download, or contain the private V3 MUSIC source.

Hosted mode requires an enrollment key issued by GOVIND-BOTS. The first enrollment validates the BotFather token and assistant user session, then saves a one-time installation key in `/data/v3_music_installation.json`. Attach persistent storage at `/data` so restarts do not create duplicate tenant registrations. The enrollment key is only for enrollment; it is not a GitHub token and must not be published.

Required hosted-agent variables:
- `V3_HOSTED_API_URL`: HTTPS URL of the GOVIND-BOTS hosted control plane.
- `V3_HOSTED_ENROLLMENT_KEY`: enrollment key supplied privately by GOVIND-BOTS.
- `API_ID`, `API_HASH`, `BOT_TOKEN`, `SESSION_STRING`, `OWNER_ID`: the deployer's own Telegram credentials.

In hosted mode, customer deployments do not need `V3MUSIC_GITHUB_TOKEN` or `MONGO_DB_URI`. Keep the existing legacy variables below only if you intentionally use the old private-core clone deployment.


V3PLUGINS is the public deployment gateway and plugin repository for **V3 MUSIC**. It starts the V3 MUSIC runtime and can load compatible add-on plugins from the `plugins/` directory.

- 🐳 Docker-based deployment.
- ☁️ Deploy on supported container platforms.
- 🖥️ Run on your own Linux VPS.
- 🔐 Tokenless customer deployment through a published core bundle.
- 🔄 Maintainer can keep direct private-core cloning with its existing token.
- 🧩 Optional external Python plugins.

> **Source and security:** The V3 MUSIC core is maintained separately in a private repository. This repository contains the deployment launcher and public plugin area. Do not publish private tokens, session strings, API hashes, or database credentials.


## 🚀 One-click / quick deploy

<div align="center">

[![Deploy to Heroku](https://www.herokucdn.com/deploy/button.svg)](https://www.heroku.com/deploy?template=https://github.com/GOVIND-BOTS/V3PLUGINS)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https%3A%2F%2Fgithub.com%2FGOVIND-BOTS%2FV3PLUGINS)

[![Deploy to Koyeb](https://www.koyeb.com/static/images/deploy/button.svg)](https://app.koyeb.com/deploy?type=git&builder=dockerfile&repository=github.com%2FGOVIND-BOTS%2FV3PLUGINS&branch=main&name=v3music&service_type=worker&command=python%20launcher.py)

[![Open Railway](https://img.shields.io/badge/Deploy%20on-Railway-7B2DFF?style=for-the-badge&logo=railway&logoColor=white)](https://railway.com/new)
[![Open Northflank](https://img.shields.io/badge/Deploy%20on-Northflank-00AEEF?style=for-the-badge)](https://app.northflank.com/)
[![Open Zeabur](https://img.shields.io/badge/Deploy%20on-Zeabur-5B4BDB?style=for-the-badge)](https://dash.zeabur.com/)
[![VPS Guide](https://img.shields.io/badge/Deploy%20on-Linux%20VPS-222222?style=for-the-badge&logo=linux&logoColor=white)](#7-linux-vps-deployment)

</div>

**Before deploying:** Configure your own Telegram, MongoDB and owner environment variables. Customer deployments do **not** need a GitHub token: the launcher downloads the latest published core bundle automatically. The maintainer publishes that bundle through GitHub Actions; see [Tokenless deployment](TOKENLESS_DEPLOYMENT.md).

- **Heroku, Render and Koyeb:** buttons open their provider-specific deployment flow using the manifests/configuration in this repository.
- **Railway:** opens a new Railway project; choose **Deploy from GitHub Repo** and select `GOVIND-BOTS/V3PLUGINS`. A true Railway one-click template button requires a template created and published from the project owner's Railway workspace.
- **Northflank:** opens the dashboard; create a Docker service from this GitHub repository.
- **Zeabur:** opens the dashboard; deploy this GitHub repository as a Dockerfile service. Zeabur's branded one-click template button requires a template created in the owner's Zeabur account.
- **VPS:** jumps directly to the copy-paste Linux deployment commands.

## 🧭 Deployment guides

Choose a platform:

| Platform | Deployment method |
|---|---|
| [Railway](#1-railway) | GitHub repository + Dockerfile |
| [Heroku](#2-heroku) | Container Registry / Docker worker |
| [Render](#3-render) | Background Worker + Docker |
| [Koyeb](#4-koyeb) | Docker deployment |
| [Northflank](#5-northflank) | Docker service |
| [Zeabur](#6-zeabur) | Git / Docker deployment |
| [Any Linux VPS](#7-linux-vps) | Docker (recommended) or Python |
| [Other Docker hosts](#8-other-docker-platforms) | Use the included Dockerfile |

---

## 🔑 1. Required environment variables

Add these variables in your hosting provider's environment/secrets settings. Use the same names on every platform.

### Required customer variables

| Variable | What to enter |
|---|---|
| `API_ID` | Telegram API ID from [my.telegram.org](https://my.telegram.org) |
| `API_HASH` | Telegram API hash from [my.telegram.org](https://my.telegram.org) |
| `BOT_TOKEN` | Your bot token from [@BotFather](https://t.me/BotFather) |
| `SESSION_STRING` | A valid Pyrogram assistant/user-account session string |
| `MONGO_DB_URI` | Your MongoDB Atlas connection URI |
| `OWNER_ID` | Your own numeric Telegram user ID. Set this so you are the bot owner. |

**Important:** `OWNER_ID` must be set to the customer's own Telegram ID. If it is left blank, the core currently falls back to the maintainer's default owner ID. `SUDO_USERS` is optional; the configured owner is automatically added to the sudo list.

### Optional variables

| Variable | Purpose |
|---|---|
| `SUDO_USERS` | Extra sudo user IDs, comma-separated; leave blank if none |
| `PUBLIC_OWNER_USERNAME` | Public owner username without `@` |
| `TAG_SESSION_STRING` | Separate personal session for tagging features |
| `REDIS_URL` | Redis connection URL; optional |
| `MONGO_DB_NAME` | MongoDB database name; default: `v3_musicbot` |
| `BOT_NAME` | Display name; default: `V3 MUSIC` |
| `MAIN_BOT_USERNAME` | Main bot username without `@` |
| `TRIGGER` | Chatbot trigger word; default: `babu` |
| `WELCOME_IMAGE` | Welcome image URL |
| `OWNER_WELCOME_IMAGE` | Owner welcome image URL |
| `START_IMAGE` | Start/promo image URL |
| `HELP_IMAGE` | Help image URL; defaults to `START_IMAGE` |
| `SUPPORT_CHAT` | Support chat URL |
| `SUPPORT_CHANNEL` | Support channel URL |
| `CHANNEL_SOURCE` | Public media source channel URL |
| `PLUGIN_REPO` | External plugin repository; default: `GOVIND-BOTS/V3PLUGINS` |
| `PLUGIN_BRANCH` | External plugin branch; default: `main` |
| `PLUGIN_DIRECTORY` | Plugin folder; default: `plugins` |
| `PLUGIN_TIMEOUT` | Plugin fetch timeout in seconds; default: `25` |

You do **not** need `V3MUSIC_GITHUB_TOKEN`, `V3MUSIC_REPOSITORY` or `V3MUSIC_BRANCH` for a customer deployment. The core bundle is downloaded automatically. A complete blank template is available in [`.env.example`](.env.example). Never commit a populated `.env` file.

### GitHub token permissions

Customers do not need to create a GitHub token. The maintainer adds one read-only token once as the `V3MUSIC_GITHUB_TOKEN` Actions secret in the public V3PLUGINS repository so GitHub Actions can build and publish the downloadable core bundle. Follow [Tokenless deployment](TOKENLESS_DEPLOYMENT.md). Never place the maintainer token in customer Railway variables or public source code.

---

## ☁️ Deployment guides

### 1. Railway

1. Open [Railway](https://railway.com/) and create a new project.
2. Choose **Deploy from GitHub Repo**.
3. Select `GOVIND-BOTS/V3PLUGINS` and branch `main`.
4. Set the service root directory to `/` (repository root).
5. Railway will use the included `Dockerfile`.
6. Add the required Telegram, MongoDB and owner variables. Do not add `V3MUSIC_GITHUB_TOKEN` for a customer deployment.
7. Deploy and open **Deployments → View Logs**.

The container starts with `python launcher.py`. For a customer deployment, check the logs for these messages:

```text
[V3PLUGINS] No GitHub token found; downloading the published V3Music core bundle.
[V3PLUGINS] Public core bundle downloaded and extracted.
[V3PLUGINS] Starting V3Music core...
```

The maintainer's own deployment may instead show `PRIVATE CORE COMMIT` when it clones the private repository directly.

### 2. Heroku

V3 MUSIC is a long-running Telegram worker, not a public website. Run it as a **worker process**, not a web dyno.

Heroku's one-click setup uses the included `app.json` and `heroku.yml` manifests to configure a Docker-based **worker**. The Heroku button is supported on eligible Cedar-generation apps; Heroku documents that Buttons cannot create Fir-generation apps. If the button is unavailable for your account, use the CLI deployment commands below. Heroku Container Registry access and a supported Heroku plan are required:

```bash
heroku login
heroku create YOUR-APP-NAME
heroku stack:set container -a YOUR-APP-NAME
heroku container:login
heroku config:set API_ID="YOUR_API_ID" -a YOUR-APP-NAME
heroku config:set API_HASH="YOUR_API_HASH" -a YOUR-APP-NAME
heroku config:set BOT_TOKEN="YOUR_BOT_TOKEN" -a YOUR-APP-NAME
heroku config:set SESSION_STRING="YOUR_SESSION_STRING" -a YOUR-APP-NAME
heroku config:set MONGO_DB_URI="YOUR_MONGODB_URI" -a YOUR-APP-NAME
heroku container:push worker -a YOUR-APP-NAME
heroku container:release worker -a YOUR-APP-NAME
heroku ps:scale worker=1 -a YOUR-APP-NAME
heroku logs --tail -a YOUR-APP-NAME
```

Add the remaining optional variables with `heroku config:set KEY="VALUE" -a YOUR-APP-NAME`. Replace every placeholder before running commands. Heroku pricing, account eligibility, and container availability depend on your current Heroku plan. The one-click button requires a supported Heroku app generation; see the [Heroku Button documentation](https://devcenter.heroku.com/articles/heroku-button).

### 3. Render

1. Click the **Deploy to Render** button above.
2. Render reads the included `render.yaml` Blueprint and prepares a Docker Background Worker.
3. Review the service, then provide the required environment variables/secrets when prompted or in the service's Environment settings.
4. Approve the deployment and inspect its logs.

Use a Background Worker because the bot runs continuously and does not need an incoming HTTP port. Do not configure a web health-check port for this worker.

### 4. Koyeb

1. Click the **Deploy to Koyeb** button above.
2. Confirm the GitHub repository, `main` branch, Dockerfile builder and worker service.
3. Add required environment variables/secrets.
4. Deploy and review runtime logs.

Choose a worker/always-on service configuration suitable for a persistent Telegram bot. Confirm the selected instance does not scale to zero.

### 5. Northflank

1. Open [Northflank](https://northflank.com/) and create a project.
2. Create a service from a Git repository.
3. Connect `GOVIND-BOTS/V3PLUGINS` and select `main`.
4. Choose Dockerfile build and point it to `/Dockerfile`.
5. Configure the start command as `python launcher.py` if required.
6. Add the required variables as runtime secrets/environment variables.
7. Deploy as a continuously running service and inspect build/runtime logs.

### 6. Zeabur

1. Open [Zeabur](https://zeabur.com/) and create a project.
2. Deploy a service from GitHub.
3. Select `GOVIND-BOTS/V3PLUGINS`.
4. Let Zeabur build with the repository's Dockerfile.
5. Add the required environment variables in the service settings.
6. Keep the service running continuously and check deployment logs.

If the platform asks for a start command, use `python launcher.py`.

---

## 🖥️ 7. Linux VPS deployment

Works on a recent Ubuntu/Debian VPS. SSH into your server first.

### Option A — Docker (recommended)

Install Docker and Git:

```bash
sudo apt update
sudo apt install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
```

Clone the deployment repository:

```bash
git clone https://github.com/GOVIND-BOTS/V3PLUGINS.git
cd V3PLUGINS
```

Create your environment file:

```bash
nano .env
```

Paste your real values (one variable per line):

```dotenv
API_ID=YOUR_API_ID
API_HASH=YOUR_API_HASH
BOT_TOKEN=YOUR_BOT_TOKEN
SESSION_STRING=YOUR_SESSION_STRING
MONGO_DB_URI=YOUR_MONGODB_URI
OWNER_ID=YOUR_OWNER_ID
```

Save the file, then protect it and build/start the container:

```bash
chmod 600 .env
sudo docker build -t v3plugins:latest .
sudo docker run -d \
  --name v3music \
  --restart unless-stopped \
  --env-file .env \
  v3plugins:latest
```

Useful commands:

```bash
# View live logs
sudo docker logs -f v3music

# Restart the bot
sudo docker restart v3music

# Stop the bot
sudo docker stop v3music

# Start the bot
sudo docker start v3music

# Check container status
sudo docker ps -a

# Update V3PLUGINS and rebuild the image
cd ~/V3PLUGINS
git pull
sudo docker build -t v3plugins:latest .
sudo docker rm -f v3music
sudo docker run -d --name v3music --restart unless-stopped --env-file .env v3plugins:latest
```

Keep `.env` safe. Do not upload it to GitHub or share it publicly.

### Option B — Direct Python on VPS

Use this only if you prefer not to use Docker. The included Dockerfile is recommended because it installs the system packages required by the runtime.

Install system dependencies on Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git ffmpeg   build-essential curl unzip ca-certificates openssl fonts-noto-core chromium
```

Install Deno:

```bash
curl -fsSL https://deno.land/install.sh | sh
echo 'export PATH="$HOME/.deno/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
deno --version
```

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/GOVIND-BOTS/V3PLUGINS.git
cd V3PLUGINS
python3 -m venv .venv
source .venv/bin/activate
```

Create and fill `.env` as shown in Option A. Load it and start the launcher:

```bash
set -a
source .env
set +a
python launcher.py
```

For a production VPS, keep the process alive with a process manager such as systemd or Supervisor. Example systemd service (change the Linux username and absolute directory to match your VPS):

Create `/etc/systemd/system/v3music.service`:

```ini
[Unit]
Description=V3 MUSIC Telegram Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=YOUR_LINUX_USER
WorkingDirectory=/home/YOUR_LINUX_USER/V3PLUGINS
EnvironmentFile=/home/YOUR_LINUX_USER/V3PLUGINS/.env
Environment="PATH=/home/YOUR_LINUX_USER/V3PLUGINS/.venv/bin:/home/YOUR_LINUX_USER/.deno/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin"
ExecStart=/home/YOUR_LINUX_USER/V3PLUGINS/.venv/bin/python launcher.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now v3music
sudo systemctl status v3music
sudo journalctl -u v3music -f
```

---

## 🐳 8. Other Docker platforms

Any host that supports a persistent Docker container can run this project.

- **Build context:** repository root
- **Dockerfile:** `Dockerfile`
- **Start command:** `python launcher.py`
- **Required runtime:** persistent/always-on worker
- **Environment:** add the required variables from the table above
- **Port:** no inbound web port is required for the Telegram polling worker

Examples include self-hosted Docker servers and managed container platforms. If a provider offers both web and worker services, choose the worker/background option.

---

## 🔄 How startup and updates work

1. The host starts this repository's `launcher.py`.
2. If `V3MUSIC_GITHUB_TOKEN` is present (maintainer deployment), the launcher clones the private core directly.
3. Otherwise, it downloads the latest `v3music-core.zip` release bundle; customer deployments need no GitHub token.
4. It installs the core's Python requirements and applies the required PyrogramMod runtime package.
5. It verifies important runtime imports and starts the core `bot.py`.

The published bundle is refreshed daily by GitHub Actions. The maintainer can also run **Actions → Publish private V3Music core** manually after a core update. See [Tokenless deployment](TOKENLESS_DEPLOYMENT.md).

## 🧩 External plugins

Put compatible Python add-ons inside `plugins/`. A plugin should expose a `register` function, for example:

```python
from pyrogram import filters

def register(app, stream, assistant):
    @app.on_message(filters.command("hello") & filters.private)
    async def hello_command(client, message):
        await message.reply_text("Hello from V3PLUGINS!")
```

Plugins run with the bot's permissions. Only add code you trust and understand.

## 🛠️ Troubleshooting

| Issue | What to check |
|---|---|
| Core bundle download fails | Confirm the maintainer has published the `v3music-core` release from GitHub Actions and that the release asset exists |
| Wrong core revision starts | Check `V3MUSIC_BRANCH` and the `[V3PLUGINS] PRIVATE CORE COMMIT` log |
| Missing environment variable | Add the required variable in the host's service settings |
| MongoDB connection error | Check URI, database user/password, network access, and allowed IP addresses |
| Bot stops after terminal closes on VPS | Use Docker restart policy or systemd/Supervisor |
| Dependency/build failure | Check build logs and confirm the host has enough memory/disk |
| Bot starts but commands do not respond | Check Telegram token/session validity and runtime logs |

## 🔒 Security checklist

- Never commit `.env`, bot tokens, API hashes, session strings, or GitHub tokens.
- Store the maintainer's read-only core token only as the `V3MUSIC_GITHUB_TOKEN` Actions secret in V3PLUGINS; customers do not need it.
- Keep the private core repository private.
- Restrict access to your hosting dashboard and VPS.
- Rotate any credential that has been exposed.
- Review third-party plugins before enabling them.

---

<div align="center">

### 💜 V3 MUSIC · Powered by GOVIND-BOTS

**Deploy it your way. Keep the music running.**

[GitHub](https://github.com/GOVIND-BOTS/V3PLUGINS) · [Telegram Bot](https://t.me/ADISHAV3MUSICBOT)

</div>
