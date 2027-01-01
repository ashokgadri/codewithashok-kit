# AI backend starter

Build a small backend with Python, FastAPI and PostgreSQL, using Claude Code. One agent builds. Two agents check.

From the video: **"AI Backend Roadmap 2027: Build a Backend With AI in 5 Steps"** (YouTube and Instagram @ashokgadridev)

New to this? Do **Part 1** first. It runs code that already works, so you know your computer is set up. Then do **Part 2** and build it yourself with AI.

## Download

1. [Download the kit as a ZIP](https://github.com/ashokgadri/codewithashok-kit/archive/refs/heads/main.zip) and unzip it.
2. Open the folder `code/ai-backend-starter`.

Or with Git:

```
git clone https://github.com/ashokgadri/codewithashok-kit.git
```

## What's in the folder

| Folder or file | What it is |
| --- | --- |
| `finished/` | The working orders API with its tests. Use it in Part 1 |
| `starter/` | The skills, agents and prompts, with no app code yet. Use it in Part 2 |
| `check_api.py` | 13 extra checks that work on both |

**What you are building:** an API that saves a customer's order and reads it back. An API is a program that other programs talk to over the web.

## Install these first

| Tool | Why you need it | Needed for |
| --- | --- | --- |
| [Python 3.12](https://www.python.org/downloads/) or newer | Runs the code. On Windows, tick "Add python.exe to PATH" | Parts 1 and 2 |
| [PostgreSQL](https://www.postgresql.org/download/) | Stores the orders. Remember the password you choose | Parts 1 and 2 |
| [Git](https://git-scm.com/downloads) | Shows the reviewer what changed | Part 2 |
| [Claude Code](https://code.claude.com/docs/en/setup) | The AI coding tool. Needs a paid Claude plan or API credit | Part 2 |

## Part 1: Run the finished API

### 1. Create two empty databases

Open **SQL Shell (psql)**, which comes with PostgreSQL on Windows, or run `psql -U postgres` on Mac or Linux. Press Enter to accept each default, type your password, then run:

```sql
CREATE DATABASE orders_finished;
CREATE DATABASE orders_starter;
```

### 2. Open a terminal in the `finished` folder

On Windows, open the folder, right-click an empty space and choose **Open in Terminal**. On Mac or Linux, use `cd` to go to the folder.

### 3. Install the packages

This makes a private Python folder called `.venv`, so nothing else on your computer changes.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Mac or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 4. Tell the code where your database is

Replace `YOUR_PASSWORD` with your PostgreSQL password. This lasts until you close the terminal, so your password isn't saved in any project file.

Windows (PowerShell):

```powershell
$env:DATABASE_URL = "postgresql://postgres:YOUR_PASSWORD@127.0.0.1:5432/orders_finished"
```

Mac or Linux:

```bash
export DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@127.0.0.1:5432/orders_finished"
```

### 5. Create the tables and run the tests

From here on, commands are written for Windows. **On Mac or Linux, type `.venv/bin/python` instead of `.venv\Scripts\python`, and `/` instead of `\`.**

```powershell
.venv\Scripts\python setup_db.py
.venv\Scripts\python -m pytest -q
```

You should see `46 passed`. A warning is fine.

### 6. Start the API and try it

```powershell
.venv\Scripts\python -m uvicorn app.main:app
```

Open <http://127.0.0.1:8000/docs>. Click **POST /orders**, then **Try it out**, paste this and click **Execute**:

```json
{
  "customer_id": 101,
  "items": [{"sku": "book_01", "quantity": 2, "unit_price": "12.50"}]
}
```

Code **201** means the order was saved. Copy the `id` from the answer and use it in **GET /orders/{order_id}** to read the order back. Press `Ctrl+C` in the terminal to stop the API.

## Part 2: Build it yourself with Claude Code

### 1. Get the `starter` folder ready

Open a new terminal in the `starter` folder. Repeat step 3 from Part 1, then step 4 with `orders_starter` at the end instead of `orders_finished`.

Then save a starting point with Git, so the reviewer can see what changed:

```
git init
git add .
git commit -m "Starter"
```

If Git asks who you are, run the two `git config` commands it shows and commit again.

### 2. Ask for a plan

In the same terminal, type `claude`. Copy the text from `prompts/01-plan.txt`, paste it and press Enter.

**Read the plan before you go on.** Ask about anything you don't understand, and ask for changes if something looks wrong.

### 3. Build, test and review

Paste the text from `prompts/02-build.txt`. Claude asks before it runs commands. Then:

- the main session writes the API
- the **tester** writes and runs tests
- the **code-reviewer** reads the change and lists problems

### 4. Check it yourself

Read the reviewer's list and decide what to fix. Then close Claude and run the 13 extra checks in the same terminal:

```powershell
.venv\Scripts\python ..\check_api.py
```

`0 failed` means every check passed. If some fail, give the output to Claude and ask it to explain the problem before fixing it. Compare your code with `finished/` at any time.

## What the skills and agents do

They live in `starter/.claude/`. On Mac, press `Cmd+Shift+.` in Finder to see this hidden folder.

| Name | Type | What it does |
| --- | --- | --- |
| `python` | Skill | Type hints, and exact decimals for money |
| `fastapi` | Skill | Checks every input and returns the right status code |
| `postgresql` | Skill | Safe queries, database rules and transactions |
| `coding-rules` | Skill | Plan first, small changes, real tests, no secrets in code |
| `tester` | Agent | Writes and runs tests. Told not to change the app |
| `code-reviewer` | Agent | Can only read files. It can't edit or run anything |

A **skill** is a file of rules Claude follows. An **agent** is a separate Claude helper with one job.

**Use them in your own project:** copy the `.claude` folder into it, then edit the rules to match your tools.

## If something goes wrong

| You see | Try this |
| --- | --- |
| `python` is not recognized | Reinstall Python and tick "Add python.exe to PATH", then open a new terminal |
| `password authentication failed` | Check the password in `DATABASE_URL`. If it has symbols such as `@`, `:` or `/`, they must be [percent-encoded](https://developer.mozilla.org/en-US/docs/Glossary/Percent-encoding) (`@` becomes `%40`) |
| `database ... does not exist` | Do Part 1, step 1 again |
| `connection refused` | Start PostgreSQL, and check that it uses port 5432 |
| `KeyError: 'DATABASE_URL'` | Do step 4 again. It is forgotten when you close the terminal |
| `relation "orders" does not exist` | Run `setup_db.py` in `finished`, or ask Claude to create the tables from `db/schema.sql` in `starter` |
| Port 8000 is already in use | Add `--port 8001` to the start command and open that port instead |

## What to expect

In the run shown in the video, all 44 tests passed, but the reviewer still found that some bad input returned a 500 error (the app broke) instead of 422 (bad input). The extra checks went from 11 of 13 to 13 of 13 after the fix.

`finished/` is the code from that run with the fix included. It has 46 tests because two were added later for that bug.

Your numbers will be different. This setup doesn't promise better code, and the reviewer can miss bugs. You still check the plan and the result.

This is a learning project. It has no login or user accounts, so don't put it on the internet as it is.

Tested on Windows 11 with Python 3.12 and PostgreSQL 18. Mac and Linux commands are included but not tested yet.
