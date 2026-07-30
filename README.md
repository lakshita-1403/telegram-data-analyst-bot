# TDS Project 1 — Data Analyst Telegram Bot

An LLM agent that answers data-analysis questions over Telegram and replies
with a single JSON object.

## How it works

```
Telegram message
      |
      v
  bot.py  (receives message, keeps short chat history for multi-turn)
      |
      v
  agent.py  (Claude + tools: run_python, fetch_url, submit_answer)
      |         - Claude reads the question, figures out the required
      |           JSON shape, fetches/loads data if needed, computes,
      |           then calls submit_answer with the final value
      v
  run.jsonl  (every step logged: question, tool calls, tool results, final answer)
      |
      v
  Flask server (same process) serves run.jsonl at /run.jsonl
      |
      v
  Bot replies: {"answer": ..., "log_url": "https://your-host/run.jsonl"}
```

## 1. Local setup

```bash
git clone <your-repo-url>
cd tds-p1-bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# now edit .env and fill in TELEGRAM_BOT_TOKEN and ANTHROPIC_API_KEY
```

Get your Telegram token from **@BotFather** (`/newbot`).
Get your Anthropic key from https://console.anthropic.com.

## 2. Run it locally

```bash
python bot.py
```

Open Telegram, find your bot by its username, and send it a test question, e.g.:

```
The following are exam scores: 45, 67, 89, 23, 90, 71. Reply with ONLY this
JSON object and nothing else: {"answer": {"average": <average score>}, "log_url": "<url>"}
```

You should get back something like:
```json
{"answer": {"average": 64.17}, "log_url": "http://localhost:8080/run.jsonl"}
```

Check `run.jsonl` in your project folder — it should have one JSON line per
step the agent took.

## 3. Test against the official grading harness

```bash
git clone https://github.com/Jivraj-18/tds-p1-t2-2026-telegram-bot
cd tds-p1-t2-2026-telegram-bot
# follow that repo's own README to point it at YOUR bot's username
# add a few of your own questions to evals/questions.json to dry-run
```

This lets you see exactly how grading will message your bot and check your
replies before the real deadline.

## 4. Deploy so it stays online 24/7

Your laptop being asleep = bot offline = fails grading. Pick a host that
keeps a background process running continuously. Two easy free-tier options:

### Option A: Render.com (recommended, simplest)
1. Push this repo to GitHub (public).
2. On Render.com: **New +** → **Web Service** → connect your GitHub repo.
3. Set **Build Command**: `pip install -r requirements.txt`
4. Set **Start Command**: `python bot.py`
5. Add environment variables (Render dashboard → Environment):
   `TELEGRAM_BOT_TOKEN`, `ANTHROPIC_API_KEY`, `LOG_PATH=run.jsonl`
6. Render gives you a public URL like `https://your-app.onrender.com`.
   Set `LOG_URL=https://your-app.onrender.com/run.jsonl` as another env var,
   then redeploy so agent.py picks it up.
7. Note: Render's free tier can spin down when idle and wake on the next
   request — if that's a problem, use their cron-ping trick or a paid tier,
   or use Railway.app instead (similar steps).

### Option B: A cheap VPS (if you already have one)
```bash
git clone <your-repo>
cd tds-p1-bot
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# put your .env in place, then keep it running with:
nohup python bot.py > bot.log 2>&1 &
```
Set `LOG_URL` to `http://<your-server-ip>:8080/run.jsonl` (open that port in
your firewall), or put nginx in front for a clean domain + HTTPS.

## 5. Submit

Register:
```
GitHub repo URL, Telegram bot username
https://github.com/you/tds-p1-bot, mydataanalystbot
```

## Notes on the agent design

- `submit_answer`'s schema is intentionally free-form (`"answer": {}`) because
  every question asks for a *different* JSON shape — the model copies the
  shape from the question text itself, it isn't hard-coded here.
- `run_python` keeps a persistent namespace across tool calls within one
  question, so Claude can load a dataframe in one step and query it in the next.
- For MOSPI-style public datasets, Claude will typically need to `fetch_url`
  a CSV/XLSX link and then `run_python` with pandas to parse it — if a
  dataset is only available as an Excel file, you may want to extend
  `run_python`'s exec globals to also expose `openpyxl`/`io.BytesIO` so it
  can `pd.read_excel(io.BytesIO(requests.get(url).content))`.
- The 8-step loop cap in `agent.py` prevents an infinite loop if the model
  gets stuck; raise it if your test questions need more back-and-forth.
