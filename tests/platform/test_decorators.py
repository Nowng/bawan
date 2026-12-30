"""Unit tests for handle_api_errors (bawan.tech-debt.p2.tool-error-unification).

The decorator maps tool exceptions to fastmcp ToolError. T9 (P2) extends it
with async support so coroutine tools get the same mapping — previously the
sync wrapper never entered the coroutine body, letting raw exceptions escape.
"""

import pytest
from fastmcp.exceptions import ToolError

from bawan.platform.decorators import handle_api_errors
from bawan.platform.errors import InvalidArgument


class TestSyncContract:
    def test_success_passes_through(self):
        @handle_api_errors()
        def tool(x: int) -> int:
            return x + 1

        assert tool(1) == 2

    def test_invalid_argument_becomes_tool_error_without_prefix(self):
        @handle_api_errors()
        def tool(code: str) -> str:
            raise InvalidArgument(f"bad code {code}")

        with pytest.raises(ToolError) as exc_info:
            tool("X")
        assert str(exc_info.value) == "bad code X"
        assert "查詢失敗" not in str(exc_info.value)

    def test_generic_exception_becomes_query_failed(self):
        @handle_api_errors()
        def tool(code: str) -> str:
            raise ValueError("boom")

        with pytest.raises(ToolError) as exc_info:
            tool("2330")
        assert str(exc_info.value) == "查詢失敗: boom"

    def test_tool_error_passes_through_unchanged(self):
        @handle_api_errors()
        def tool() -> str:
            raise ToolError("already user-facing")

        with pytest.raises(ToolError) as exc_info:
            tool()
        assert str(exc_info.value) == "already user-facing"

    def test_use_code_param_includes_code_in_log(self, caplog):
        @handle_api_errors(use_code_param=True)
        def tool(code: str) -> str:
            raise ValueError("boom")

        with caplog.at_level("ERROR"):
            with pytest.raises(ToolError):
                tool("2330")
        assert "2330" in caplog.text


class TestAsyncContract:
    @pytest.mark.asyncio
    async def test_async_success_passes_through(self):
        @handle_api_errors()
        async def tool(x: int) -> int:
            return x + 1

        assert await tool(1) == 2

    @pytest.mark.asyncio
    async def test_async_invalid_argument_becomes_tool_error(self):
        @handle_api_errors()
        async def tool(code: str) -> str:
            raise InvalidArgument(f"bad code {code}")

        with pytest.raises(ToolError) as exc_info:
            await tool("X")
        assert str(exc_info.value) == "bad code X"

    @pytest.mark.asyncio
    async def test_async_generic_exception_becomes_query_failed(self):
        @handle_api_errors()
        async def tool(code: str) -> str:
            raise ValueError("boom")

        with pytest.raises(ToolError) as exc_info:
            await tool("2330")
        assert str(exc_info.value) == "查詢失敗: boom"

    @pytest.mark.asyncio
    async def test_async_tool_error_passes_through(self):
        @handle_api_errors()
        async def tool() -> str:
            raise ToolError("already user-facing")

        with pytest.raises(ToolError) as exc_info:
            await tool()
        assert str(exc_info.value) == "already user-facing"

    @pytest.mark.asyncio
    async def test_async_use_code_param_includes_code_in_log(self, caplog):
        @handle_api_errors(use_code_param=True)
        async def tool(code: str) -> str:
            raise ValueError("boom")

        with caplog.at_level("ERROR"):
            with pytest.raises(ToolError):
                await tool("2330")
        assert "2330" in caplog.text

    @pytest.mark.asyncio
    async def test_decorated_async_fn_is_still_coroutine_function(self):
        # FastMCP dispatches on coroutine detection; the wrapper must preserve it.
        import inspect

        @handle_api_errors()
        async def tool() -> int:
            return 1

        assert inspect.iscoroutinefunction(tool)


class TestRegistrationCompat:
    def test_wraps_preserves_metadata(self):
        @handle_api_errors()
        def tool(code: str) -> str:
            """Docstring for schema extraction."""
            return code

        assert tool.__name__ == "tool"
        assert tool.__doc__ == "Docstring for schema extraction."
