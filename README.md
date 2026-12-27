# IT Help Desk

A small help website for common IT problems: Wi-Fi, DNS, VPN, IPsec, IP addresses and phishing.
Read a guide, or describe the problem in the chat. The assistant is told to look up the guides before it answers.

**[Open the live site](https://jallah-it-help-desk.onrender.com)**. It runs on free hosting, so the first visit can take about a minute.

I built it to try [AI Connect](https://github.com/tensorpass/aiconnect), the open source SDK by TensorPass.

## How it works

1. The guides are Markdown files in `guides/`.
2. A FastAPI server shows each guide as a web page.
3. The same server is an MCP server at `/api/mcp`. MCP is a standard way to give an AI model tools.
4. The AI Connect chat uses two read-only tools: `search_guides` finds a guide, and `get_guide` reads it.

The visitor's own AI account answers, so the site holds no AI provider key.

## Run it

You need Python 3.12 or newer. On Windows, in this folder:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
copy .env.example .env
.venv\Scripts\python -m uvicorn app.main:app --port 8000 --env-file .env
```

Open http://localhost:8000.

Settings go in `.env`. Both can stay empty on your own computer.

| Setting | What it is for |
| --- | --- |
| `TENSORPASS_SITE_KEY` | Your public site key (`tpk_...`). It turns on TensorPass sign-in and a few free answers. |
| `SITE_HOST` | The site's address once it is online, such as `help.example.com`. The MCP server refuses other hosts. |

## Test it

```powershell
.venv\Scripts\python -m pytest
```

The tests cover the search, the pages, both tools and a request from another website. They do not test the AI's answers.

## Add a guide

Copy a file in `guides/`, change the text, and restart the server. The header needs `title`, `summary`, `order` and `keywords`.

## Limits

- The search matches English words. The assistant is told to translate the question first.
- An AI can make mistakes, so each guide says when to ask an IT team.
- Visitors must never type passwords, private keys or login codes in the chat.
