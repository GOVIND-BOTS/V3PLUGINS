# Tokenless customer deployment

V3PLUGINS customers do not need a GitHub token. The launcher downloads the
published `v3music-core.zip` release asset from this public repository.

## One-time maintainer setup

1. Open **GOVIND-BOTS/V3PLUGINS → Settings → Secrets and variables → Actions**.
2. Add a repository secret named `V3MUSIC_GITHUB_TOKEN`.
3. Set its value to the maintainer's fine-grained GitHub token with **Contents: Read-only**
   access to the private `GOVIND-BOTS/v3_musicbot` repository.
4. Open **Actions → Publish private V3Music core → Run workflow** and publish branch `main`.

The workflow runs once daily as well. Run it manually after an important core update
if you want customer deployments to receive that update immediately.

## Customer Railway setup

Deploy `GOVIND-BOTS/V3PLUGINS` from GitHub. Set the bot's normal Telegram,
MongoDB and owner variables. Do **not** add `V3MUSIC_GITHUB_TOKEN`.
On startup, the launcher downloads the latest published core bundle and installs
its requirements.

## Maintainer's own Railway setup

The existing `V3MUSIC_GITHUB_TOKEN` path is preserved. If the variable is present,
the launcher continues cloning the private repository directly, so the maintainer's
current deployment can keep its existing environment variables.

## Important

The GitHub repository `v3_musicbot` stays private. The generated release asset in
`V3PLUGINS` is public so customer Railway containers can download it without
credentials. Any source code included in that bundle can technically be inspected
by someone who downloads it; this design protects the private Git repository and
removes the customer's GitHub-token requirement, but it is not source-code DRM.
