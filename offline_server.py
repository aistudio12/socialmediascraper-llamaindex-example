"""Launch the pinned MCP adapter for offline tools only."""
import os
import sys

os.environ.pop("SOCIALMEDIASCRAPER_API_KEY", None)
os.environ["SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS"] = "false"
os.environ["SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD"] = "0"


def deny_connections(event, args):
    if event == "socket.connect":
        raise RuntimeError("This offline example does not permit network connections")


sys.addaudithook(deny_connections)

from socialmediascraper_mcp.server import main

if __name__ == "__main__":
    main()
