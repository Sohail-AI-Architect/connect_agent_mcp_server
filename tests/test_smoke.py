import asyncio

from dynamic_tool_function.dynamic_tool import dynamic_tool_func


class DummyRunContext:
    def __init__(self, context):
        self.context = context


class DummyCtx:
    def __init__(self, context):
        self.run_context = DummyRunContext(context)


def test_dynamic_tool_filter_allows_age_over_20():
    assert asyncio.run(dynamic_tool_func(DummyCtx({"age": 25}), tool=None)) is True


def test_dynamic_tool_filter_blocks_age_20_or_below():
    assert asyncio.run(dynamic_tool_func(DummyCtx({"age": 20}), tool=None)) is False
    assert asyncio.run(dynamic_tool_func(DummyCtx({"age": 10}), tool=None)) is False


def test_dynamic_tool_filter_handles_missing_or_invalid_age():
    assert asyncio.run(dynamic_tool_func(DummyCtx({}), tool=None)) is False
    assert asyncio.run(dynamic_tool_func(DummyCtx({"age": "oops"}), tool=None)) is False
    assert asyncio.run(dynamic_tool_func(DummyCtx(None), tool=None)) is False


def test_connection_uses_env_default(monkeypatch):
    from my_config.gemini_config import connection

    monkeypatch.setenv("MCP_SERVER_URL", "http://localhost:9999/mcp/")
    params = connection()
    assert params["url"] == "http://localhost:9999/mcp/"


def test_connection_accepts_explicit_url(monkeypatch):
    from my_config.gemini_config import connection

    monkeypatch.setenv("MCP_SERVER_URL", "http://localhost:9999/mcp/")
    params = connection("http://example.com/mcp/")
    assert params["url"] == "http://example.com/mcp/"
