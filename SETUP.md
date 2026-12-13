# Setup, step by step (GitHub web site only - no apps to install)

You need: a GitHub account, a Telegram account, and the free site cron-job.org. Allow about 30 minutes the first time.

## 1. Make the repository
1. Open https://github.com and sign in. Click the **+** at the top right -> **New repository**.
2. Name it (for example `ROBLOX-STUDIO`). Choose **Public** (public repositories get unlimited free build minutes).
   Do NOT tick "Add a README". Click **Create repository**.

## 2. Upload the files (ONE small upload, about 4 MB)
1. Unzip `ROBLOX-STUDIO.zip` on your computer. **Do not upload the zip itself** - GitHub cannot open zip files.
2. Open the unzipped folder, then open the folder `UPLOAD-ALL-OF-THIS`.
3. In your empty repository click **uploading an existing file**.
4. In the folder `UPLOAD-ALL-OF-THIS` press **Ctrl+A** (select all) and drag everything into the browser window.
   (`.github` and the other folders come along. About 53 files, 4 MB - nothing big.)
5. Wait until every file shows a green check, scroll down and click **Commit changes**.
6. Check the repository shows `.github`, `assets`, `bot`, `ci`, `docs`, `engine_overlay`, `tests` and loose files, and that
   `.github/workflows` contains `bot.yml` and `render.yml`.

The 100 MB engine is NOT uploaded: every render downloads the public Town Story Engine from GitHub itself (a fixed
version, see `ci/get_engine.py`) and lays the changes from `engine_overlay` over it.

## 3. Make the Telegram bot
1. In Telegram search for **@BotFather**, send `/newbot`, give a name and a username ending in `bot`.
2. BotFather sends a long **token** (looks like `123456:ABC...`). Keep it secret.

## 4. Give the token to GitHub
1. In your repository: **Settings -> Secrets and variables -> Actions -> New repository secret**.
2. Name: `TELEGRAM_TOKEN`. Value: the token from BotFather. **Add secret**.
3. Still on that page open the **Variables** tab -> **New repository variable**. Name: `TOKEN_EXPIRES`.
   Value: the date your GitHub token (step 6) expires, for example `01.03.2027`. The bot shows it in a small line at
   the bottom of every message so you remember to renew it.

## 5. Allow the workflows to write
**Settings -> Actions -> General**: under "Workflow permissions" choose **Read and write permissions**, tick
"Allow GitHub Actions to create and approve pull requests" is not needed. Click **Save**.

## 6. A GitHub token for cron-job.org (it wakes the bot)
1. Click your profile picture -> **Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens ->
   Generate new token**.
2. Name `cron`, expiration **90 days**, Repository access **Only select repositories** -> your repository.
3. Under **Permissions -> Repository permissions** set **Actions: Read and write**. Generate and copy the token
   (starts with `github_pat_`). Write down the expiry date and put it in the `TOKEN_EXPIRES` variable from step 4.

## 7. cron-job.org (wakes the bot every 2 minutes)
1. Make a free account at https://cron-job.org and click **Create cronjob**.
2. Title: `ROBLOX STUDIO`.
3. URL: `https://api.github.com/repos/YOUR_GITHUB_NAME/YOUR_REPO_NAME/actions/workflows/bot.yml/dispatches`
4. Schedule: **every 2 minutes**.
5. **Advanced**: Request method **POST**. Request body: `{"ref":"main"}`. Headers (add each):
   * `Authorization` = `Bearer github_pat_...` (your token from step 6, with the word Bearer and a space)
   * `Accept` = `application/vnd.github+json`
   * `X-GitHub-Api-Version` = `2022-11-28`
   * `User-Agent` = `cron-job`
   * `Content-Type` = `application/json`
6. Save, then press **Test run**. A "204" answer means it worked. (Your repository's default branch must be `main`.)

## 8. First test
1. In Telegram open your bot and send `/start`. The first reply can take up to about 2 minutes (GitHub has to start
   the listener). The first chat that sends `/start` becomes the owner; the bot ignores everybody else.
2. Send `/test`. It draws a short test video (about 15 seconds) and sends a link when done.
3. Look at **Actions** in the repository to see the runs. A red cross means something failed: send `/log` to the bot.

## Everyday use
1. Send the **MP3** (your voice) and the **story.json** (in any order, as files; pasting the JSON as text also works).
2. The bot answers with a time estimate (measured on the real GitHub machine). Close Telegram and wait.
3. `/status` shows progress; you also get messages at 25 %, 50 % and 75 %, then the final link.
4. Download the video from the link within 3 days (older videos are deleted automatically).

Commands: `/start` `/status` `/test` `/cancel` `/clear` `/devam` (continue a stuck job) `/log`

## Every 90 days
Make a new token (step 6), edit the cron-job.org header, and update the `TOKEN_EXPIRES` variable.

## If something goes wrong
* No answer from the bot for more than 5 minutes: open **Actions** -> `bot` and look for a run; check cron-job.org "history".
* A render stopped: send `/devam`. If it stops again send `/log` and read the last lines.
* `story.json` problems: the bot repairs small mistakes by itself and tells you how many. A file it cannot read at all
  gets a clear message with the reason; fix it and send it again.
