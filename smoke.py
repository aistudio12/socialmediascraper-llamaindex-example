"""Exercise real LlamaIndex FunctionTools over local MCP stdio, without an LLM."""
import asyncio
import json
import sys
from pathlib import Path


def deny_connections(event, args):
    if event == "socket.connect":
        raise RuntimeError("No network connections are permitted during this smoke test")


sys.addaudithook(deny_connections)

from llama_index.tools.mcp import BasicMCPClient, McpToolSpec

ALLOWED = ["list_operations", "describe_operation", "preview_request"]


def unpack(output):
    """Read the actual MCP result inside LlamaIndex's ToolOutput."""
    raw = output.raw_output
    value = raw.model_dump(mode="json", by_alias=True)
    if value.get("isError"):
        raise ValueError("MCP tool returned a validation error")
    if isinstance(value.get("structuredContent"), dict):
        return value["structuredContent"]
    blocks = value.get("content", [])
    text = "\n".join(b["text"] for b in blocks if b.get("type") == "text")
    result = json.loads(text)
    if not isinstance(result, dict):
        raise TypeError("Expected an MCP JSON object")
    return result


async def run():
    client = BasicMCPClient(
        sys.executable,
        args=[str(Path(__file__).with_name("offline_server.py").resolve())],
        env={
            "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
            "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0",
        },
    )
    tools = await McpToolSpec(client=client, allowed_tools=ALLOWED).to_tool_list_async()
    by_name = {tool.metadata.name: tool for tool in tools}
    assert set(by_name) == set(ALLOWED), "Only the three offline tools should be exposed"
    checks = ["real FunctionTool discovery", "execute_request absent"]

    async def call(name, **kwargs):
        return unpack(await by_name[name].acall(**kwargs))

    catalog = await call("list_operations", limit=100)
    assert catalog["total"] == 197 and len(catalog["operations"]) == 100
    checks.append("197 dated operations with first-page limit")
    page = await call("list_operations", offset=100, limit=100)
    assert len(page["operations"]) == 97
    checks.append("second catalog page contains remaining 97 operations")
    filtered = await call("list_operations", search="youtube", limit=100)
    assert filtered["total"] > 0
    assert all("youtube" in row["operation_id"] for row in filtered["operations"])
    checks.append("operation search")
    described = await call("describe_operation", operation_id="youtube_profile")
    assert described["method"] == "GET" and described["path"] == "/v1/youtube/profile"
    assert "channel_id" in described["resolved_required_any_of"][0]
    checks.append("describe exact fields and resolved required alternatives")

    examples = [
        ("youtube_profile", {"channel_id": "UC_SYNTHETIC_EXAMPLE"}),
        ("instagram_profile", {"handle": "synthetic_example", "trim": True}),
        ("tiktok_profile", {"handle": "synthetic_example"}),
        ("reddit_search", {"query": "synthetic example topic"}),
    ]
    for index, (operation, parameters) in enumerate(examples):
        plan = await call(
            "preview_request", operation_id=operation, parameters=parameters,
            idempotency_key=f"synthetic-preview-{index:03d}",
        )
        assert plan["operation_id"] == operation
        assert plan["method"] == "GET" and plan["url"].startswith("https://socialmediascraper.org/v1/")
        assert plan["body"] is None and plan["estimated_usd"] is not None
        checks.append(f"synthetic offline preview: {operation}")
        print("SYNTHETIC_PLAN " + json.dumps({"synthetic": True, "dataRequestSent": False, **plan}))

    rejected = [
        ("unknown operation", "missing_operation", {"handle": "synthetic_example"}),
        ("missing required alternative", "youtube_profile", {}),
        ("unknown field", "instagram_profile", {"handle": "synthetic_example", "unknown": True}),
        ("wrong primitive type", "instagram_profile", {"handle": "synthetic_example", "trim": "yes"}),
    ]
    for label, operation, parameters in rejected:
        try:
            await call("preview_request", operation_id=operation, parameters=parameters,
                       idempotency_key="synthetic-invalid-001")
        except (ValueError, TypeError):
            checks.append("rejected: " + label)
        else:
            raise AssertionError("Invalid input was accepted: " + label)

    result = {"checksPassed": len(checks), "checks": checks,
              "transport": "local stdio", "framework": "LlamaIndex MCP FunctionTools",
              "llmCalled": False, "providerKeyRequired": False, "dataRequestsSent": 0}
    print("SMOKE_RESULT " + json.dumps(result))
    return result


if __name__ == "__main__":
    asyncio.run(run())
