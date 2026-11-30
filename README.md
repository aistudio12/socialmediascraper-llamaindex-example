# SocialMediaScraper: LlamaIndex offline MCP example

Provider-authored with AI assistance. This independent MIT example connects real LlamaIndex `BasicMCPClient` / `McpToolSpec` to the separate [SocialMediaScraper](https://socialmediascraper.org/) Python stdio adapter. It is not a LlamaHub listing, a PyPI integration package, or a hosted data service.

## What you can try without a key

Search a dated catalog of 197 operations, inspect exact operation inputs, and create four synthetic request plans for YouTube, Instagram, TikTok and Reddit. The adapter has four tools, but this example deliberately exposes only `list_operations`, `describe_operation`, and `preview_request` to LlamaIndex. No language model, embeddings, API key, customer account or paid data request is needed for this deterministic first experience.

## Install and run

Python 3.11+ and Git are required. Use a fresh virtual environment:

```sh
git clone https://github.com/aistudio12/socialmediascraper-llamaindex-example.git
cd socialmediascraper-llamaindex-example
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python smoke.py
```

Windows uses `.venv\Scripts\activate`. Dependencies are downloaded during installation. Runtime uses local pipes. Direct dependency versions are pinned; this is not a complete transitive lockfile. The MCP adapter is installed from the immutable source commit `0153137aaf8aec4643e99eba77934819e8bd2f6c`, not a published PyPI package.

The essential LlamaIndex connection is:

```python
client = BasicMCPClient(sys.executable, args=[absolute_offline_server_path])
tools = await McpToolSpec(
    client=client,
    allowed_tools=["list_operations", "describe_operation", "preview_request"],
).to_tool_list_async()
# Call a real FunctionTool directly; no LLM is involved.
result = await by_name["preview_request"].acall(
    operation_id="youtube_profile",
    parameters={"channel_id": "UC_SYNTHETIC_EXAMPLE"},
    idempotency_key="synthetic-preview-001",
)
```

See `smoke.py` for the complete runnable setup, tool-name map and MCP structured-result handling. Tool metadata can be passed to a separately configured LlamaIndex agent, but agent reasoning and model-provider integration are outside this example's test scope.

## Outputs and validation

Each `SYNTHETIC_PLAN` is a proposed method/URL/body, idempotency key and dated price estimate; it is not returned social data. Its `live_status` is provider-declared snapshot metadata, not a live request executed or verified by this example. The example checks both catalog pages, search, exact required alternatives, four valid previews, and rejection of unknown operations, missing identifiers, unknown fields and wrong primitive types. It fails if `execute_request` enters the allowed tool set.

Runtime verified on a standard public GitHub Ubuntu runner, Python 3.11: **14/14 checks passed**, four synthetic plans, 0 LLM calls and 0 social-data requests. The job took 29 seconds; the actual smoke step took 8 seconds. [Public CI evidence](https://github.com/aistudio12/socialmediascraper-llamaindex-example/actions/runs/46497216110) tested runtime commit `9c886e37d32a008147a9f5a219088da682d1b7dd`. The four expected validation-error messages are successful negative checks. Later README-only changes do not change this tested code.

`offline_server.py` forces paid execution off, removes the provider-key environment variable and sets the process estimate budget to zero. Both processes install a Python audit hook that rejects `socket.connect` during this example. This is a diagnostic guard, not an OS security sandbox or an account-wide billing cap. It does not govern unrelated processes or code a user changes later. Installation itself needs network access.

## Snapshot, errors and fees

The adapter bundles 197 operations from a dated OpenAPI snapshot, version `2026-11-23.2`. That version string does not prove byte equality with the current website: a later observed public contract adds optional `x-price-version` headers across the operations. Inspect the [current OpenAPI](https://socialmediascraper.org/openapi.json), [operation docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before real execution. This example never tries to reconcile or execute against the live paid API.

MIT source and offline previews are free. Real data is a separate prepaid service requiring a customer's own `x-api-key`, per-logical-request `Idempotency-Key`, and explicit execution approval. The local adapter's process estimate budget is not a shared or server-enforced account limit. Do not add customer keys to this repository or tool arguments. Changed inputs or another page are another logical request; unknown timeouts do not prove a request was free.

LlamaIndex's wrapper is not a substitute for the adapter's JSON Schema validation. Read `describe_operation` before planning. MCP `isError` results cause this example to fail rather than being treated as empty data. Available transcripts and accessible source content depend on the operation. Numeric rate limits, CORS, SLA, hosted OAuth, paid responses and every desktop client UI are not verified here.

## Next steps

The [20 scenario guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md) cover bounded research inputs, provenance and limitations. They are later documentation at a separate commit, not files claimed to exist in the pinned runtime revision. For the actual service and account documentation, visit [SocialMediaScraper](https://socialmediascraper.org/).

This client retrieves/plans social-data research; it does not post to social networks, generate images or videos, or bypass source restrictions. All example identifiers are synthetic; no customer or private social data is bundled.

## Framework references

- [Official LlamaIndex MCP client guide](https://developers.llamaindex.ai/python/framework/module_guides/mcp/llamaindex_mcp/)
- [Current contribution rules](https://github.com/run-llama/llama_index/blob/main/CONTRIBUTING.md): new integration packages belong in independent repositories, rather than new-package PRs to the monorepo.

License: MIT; see `LICENSE`. Framework and adapter dependencies retain their own licenses.
