"""The help desk website, and the MCP server that lets the AI chat read its guides."""

import html
import json
import os
import re
from contextlib import asynccontextmanager
from pathlib import Path
from string import Template

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from markdown_it import MarkdownIt
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations

from app import guides as library

ROOT = Path(__file__).resolve().parent.parent
GUIDES = library.load()
PAGE = Template((ROOT / "static" / "page.html").read_text(encoding="utf-8"))
MARKDOWN = MarkdownIt("commonmark", {"html": False})
MAX_QUERY = 300

# The public address of the site once it is online, such as help.example.com. Empty on your own computer.
SITE_HOST = os.environ.get("SITE_HOST", "").strip()
# The key is public by design, but it must have the right shape before it goes into the page.
SITE_KEY = os.environ.get("TENSORPASS_SITE_KEY", "").strip()
if SITE_KEY and not re.fullmatch(r"tpk_[A-Za-z0-9_-]+", SITE_KEY):
    raise RuntimeError("TENSORPASS_SITE_KEY must start with tpk_ and hold only letters, digits, _ and -")

mcp = MCPServer("it-help-desk", version="0.1.0", instructions="Troubleshooting guides for common IT problems.")
READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False)


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def search_guides(query: str) -> str:
    """Find troubleshooting guides. Pass the problem in a few English words, such as "vpn connected websites".

    Returns up to 3 guides, best match first, or an empty list when no guide fits.
    """
    found = library.search(GUIDES, query[:MAX_QUERY])
    return json.dumps(
        [{"id": g.id, "title": g.title, "summary": g.summary, "url": f"/guides/{g.id}"} for g in found]
    )


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def get_guide(guide_id: str) -> str:
    """Read one full guide. Pass an id that search_guides returned."""
    guide = GUIDES.get(guide_id)
    if guide is None:
        raise ToolError("No guide has that id. Call search_guides to find one.")
    return json.dumps({"title": guide.title, "url": f"/guides/{guide.id}", "steps": guide.body})


hosts = ["localhost:*", "127.0.0.1:*"]
origins = ["http://localhost:*", "http://127.0.0.1:*"]
if SITE_HOST:
    hosts.append(SITE_HOST)
    origins.append(f"https://{SITE_HOST}")
mcp_app = mcp.streamable_http_app(
    streamable_http_path="/api/mcp",
    stateless_http=True,
    json_response=True,
    max_request_body_size=64 * 1024,
    transport_security=TransportSecuritySettings(allowed_hosts=hosts, allowed_origins=origins),
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="IT Help Desk", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
app.router.routes.extend(mcp_app.routes)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


def render(title: str, content: str, page: str) -> str:
    key = f'data-site-key="{SITE_KEY}"' if SITE_KEY else ""
    return PAGE.substitute(title=html.escape(title), content=content, site_key=key, page=page)


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    items = "".join(
        f'<li><a href="/guides/{g.id}">{html.escape(g.title)}</a><p>{html.escape(g.summary)}</p></li>'
        for g in GUIDES.values()
    )
    return render(
        "IT Help Desk",
        "<h1>What isn't working?</h1>"
        '<p class="lead">Pick your problem below, or <a href="#chat">describe it in the chat</a>.</p>'
        f'<ul class="guides">{items}</ul>',
        "home-page",
    )


@app.get("/guides/{guide_id}", response_class=HTMLResponse)
def guide_page(guide_id: str) -> str:
    guide = GUIDES.get(guide_id)
    if guide is None:
        raise HTTPException(404, "Guide not found")
    return render(
        guide.title,
        f'<p><a href="/">All guides</a></p><article><h1>{html.escape(guide.title)}</h1>'
        f'<p class="lead">{html.escape(guide.summary)}</p>{MARKDOWN.render(guide.body)}</article>',
        "guide-page",
    )


@app.get("/.well-known/tensorpass-site.txt", response_class=PlainTextResponse)
def site_proof() -> str:
    """Shows TensorPass that this address belongs to the owner of the site key."""
    if not SITE_KEY:
        raise HTTPException(404, "No site key is set")
    return f"tensorpass-key={SITE_KEY}\n"


@app.get("/health")
def health() -> dict[str, int | str]:
    return {"status": "ok", "guides": len(GUIDES)}
