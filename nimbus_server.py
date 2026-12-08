import os
from pathlib import Path

import chromadb
from mcp.server.fastmcp import FastMCP

ROLES = ["hr", "manager", "finance", "employee"]

# Set in Claude Desktop's config file, never from the chat
ROLE = os.environ.get("NIMBUS_ROLE", "employee")
if ROLE not in ROLES:
    raise SystemExit(f"Unknown role: {ROLE}. Use one of {ROLES}")

client = chromadb.PersistentClient(path=str(Path(__file__).parent / "db"))
collection = client.get_collection("nimbus")
mcp = FastMCP("nimbus")
@mcp.tool()
def check_current_role() -> str:
    """Check the role loaded by the Nimbus server."""
    return ROLE


@mcp.tool()
def search_company_docs(question: str) -> list[str]:
    """Search Nimbus company documents the current user may read."""
    result = collection.query(
        query_texts=[question],
        n_results=8,
        where={f"role_{ROLE}": True},  # RBAC filter
    )
    return result["documents"][0]


if __name__ == "__main__":
    mcp.run()