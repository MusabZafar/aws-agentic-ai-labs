"""Local, read-only MCP service. Keep stdout reserved for the protocol."""

from mcp.server.fastmcp import FastMCP

server = FastMCP("delivery-desk", log_level="WARNING")


@server.tool()
def delivery_status(order_id: str) -> dict[str, str]:
    """Look up the delivery status of an order by ID, for example ORD-42."""
    status = {"ORD-42": "in transit", "ORD-17": "delivered"}.get(order_id, "unknown order")
    return {"order_id": order_id, "status": status}


if __name__ == "__main__":
    server.run(transport="stdio")
