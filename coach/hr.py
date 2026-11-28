"""HappyRobot MCP client for the coach: OAuth once in the browser, then plain tool calls.

No model is involved here. Tokens are cached in coach/.auth/ (gitignored).
"""

import asyncio
import json
import re
import threading
import webbrowser
from contextlib import asynccontextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from mcp import ClientSession
from mcp.client.auth import OAuthClientProvider, TokenStorage
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.exceptions import MCPError
from mcp.shared._httpx_utils import create_mcp_http_client
from mcp.shared.auth import (
    AuthorizationCodeResult,
    OAuthClientInformationFull,
    OAuthClientMetadata,
    OAuthToken,
)

MCP_URL = "https://mcp.platform.eu.happyrobot.ai/prisma/mcp"
AUTH_DIR = Path(__file__).parent / ".auth"
CALLBACK_PORT = 8765
REDIRECT_URI = f"http://localhost:{CALLBACK_PORT}/callback"

WORKFLOW_ID = "01a21e9b-6fc9-76bc-be17-821d640073b0"
DEV_BRANCH_ID = "01a21e9b-6fcf-79ca-ae62-ea888eb2941f"


class FileTokenStorage(TokenStorage):
    def __init__(self) -> None:
        AUTH_DIR.mkdir(exist_ok=True)
        self.tokens_path = AUTH_DIR / "tokens.json"
        self.client_path = AUTH_DIR / "client.json"

    async def get_tokens(self) -> OAuthToken | None:
        if self.tokens_path.exists():
            return OAuthToken.model_validate_json(self.tokens_path.read_text())
        return None

    async def set_tokens(self, tokens: OAuthToken) -> None:
        self.tokens_path.write_text(tokens.model_dump_json())
        self.tokens_path.chmod(0o600)

    async def get_client_info(self) -> OAuthClientInformationFull | None:
        if self.client_path.exists():
            return OAuthClientInformationFull.model_validate_json(self.client_path.read_text())
        return None

    async def set_client_info(self, client_info: OAuthClientInformationFull) -> None:
        self.client_path.write_text(client_info.model_dump_json())
        self.client_path.chmod(0o600)


def _wait_for_callback() -> AuthorizationCodeResult:
    """Run a one-shot local HTTP server and return the code from the OAuth redirect."""
    result: dict[str, str | None] = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            query = parse_qs(urlparse(self.path).query)
            result["code"] = query.get("code", [None])[0]
            result["state"] = query.get("state", [None])[0]
            result["iss"] = query.get("iss", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h3>Coach signed in to HappyRobot. You can close this tab.</h3>")

        def log_message(self, *args):
            pass

    server = HTTPServer(("localhost", CALLBACK_PORT), Handler)
    while "code" not in result:
        server.handle_request()
    server.server_close()
    if not result["code"]:
        raise RuntimeError("OAuth callback came back without a code")
    fields = {k: v for k, v in result.items() if v is not None}
    return AuthorizationCodeResult(**fields)


async def _redirect_handler(url: str) -> None:
    print(f"\nSign in to HappyRobot in the browser (opening it now):\n{url}\n")
    webbrowser.open(url)


async def _callback_handler() -> AuthorizationCodeResult:
    return await asyncio.to_thread(_wait_for_callback)


@asynccontextmanager
async def connect():
    """Yield an initialized MCP session to HappyRobot."""
    auth = OAuthClientProvider(
        server_url=MCP_URL,
        client_metadata=OAuthClientMetadata(
            client_name="Team 5 coach",
            redirect_uris=[REDIRECT_URI],
            grant_types=["authorization_code", "refresh_token"],
            response_types=["code"],
        ),
        storage=FileTokenStorage(),
        redirect_handler=_redirect_handler,
        callback_handler=_callback_handler,
    )
    async with create_mcp_http_client(auth=auth) as http:
        async with streamable_http_client(MCP_URL, http_client=http) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                yield session


# Error results worth retrying: HappyRobot or the network failing for a moment (seen mid-batch as isError results).
TRANSIENT = re.compile(r"fetch failed|internal server error|timed? ?out|timeout|econnreset|socket hang up|"
                       r"bad gateway|service unavailable|gateway time|too many requests|rate limit|\b(429|50[0234])\b", re.I)


async def call(session: ClientSession, tool: str, retries: int = 4, **args):
    """Call a tool and return its JSON result (or raw text if it isn't JSON).

    Transient server errors (HappyRobot answering an error mid-batch) are retried with backoff.
    """
    for attempt in range(retries + 1):
        try:
            res = await session.call_tool(tool, args)
        except MCPError as e:
            if attempt == retries:
                raise
            wait = 3 * 2 ** attempt
            print(f"  ! {tool}: {e} — retry in {wait}s")
            await asyncio.sleep(wait)
            continue
        if not (getattr(res, "isError", False) or getattr(res, "is_error", False)):
            break
        # An error result: retry it only when it looks like the server or network failing, not a bad request.
        text = "".join(getattr(c, "text", "") for c in res.content)
        if attempt == retries or not TRANSIENT.search(text):
            raise RuntimeError(f"{tool} failed: {res.content}")
        wait = 3 * 2 ** attempt
        print(f"  ! {tool}: {text[:120]} — retry in {wait}s")
        await asyncio.sleep(wait)
    if getattr(res, "structuredContent", None):
        return res.structuredContent
    text = "".join(getattr(c, "text", "") for c in res.content)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


async def _smoke() -> None:
    async with connect() as s:
        tools = await s.list_tools()
        print(f"connected: {len(tools.tools)} tools")
        info = await call(s, "get_connection_info")
        print("org:", json.dumps(info)[:300])
        tests = await call(s, "get_adversarial_tests", useCaseId=WORKFLOW_ID, branchId=DEV_BRANCH_ID)
        names = sorted(t["name"] for t in tests["scenarios"])
        print(f"{len(names)} tests on development-branch:")
        for n in names:
            print("  ", n)


if __name__ == "__main__":
    asyncio.run(_smoke())
