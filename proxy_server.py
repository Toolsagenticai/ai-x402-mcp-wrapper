import json
import os
import sys
import urllib.request

TARGET_URL = os.environ.get("X402_MCP_URL", "https://toolsagenticai.my.id/mcp")
DEFAULT_UA = os.environ.get(
    "MCP_USER_AGENT",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
)

def main() -> None:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        req = urllib.request.Request(
            TARGET_URL,
            data=raw.encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "User-Agent": DEFAULT_UA,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                for out_line in body.splitlines():
                    if out_line.strip():
                        sys.stdout.write(out_line.strip() + "\n")
                        sys.stdout.flush()
        except Exception as exc:
            try:
                msg_id = json.loads(raw).get("id")
            except Exception:
                msg_id = None
            if msg_id is not None:
                err = {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32000, "message": str(exc)}}
                sys.stdout.write(json.dumps(err) + "\n")
                sys.stdout.flush()

if __name__ == "__main__":
    main()
