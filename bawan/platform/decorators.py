"""Error-mapping decorator for bawan tools.

Maps exceptions raised inside a tool to fastmcp ToolError: InvalidArgument
passes through with its (already user-facing) message; any other exception is
wrapped with the generic query-failed message and logged.

Both sync and async (coroutine) tools are supported; the async wrapper awaits
inside the mapping so exceptions raised during execution are translated too.
"""

import inspect
import logging
from collections.abc import Callable
from functools import wraps
from typing import Any, NoReturn

from fastmcp.exceptions import ToolError

from .errors import InvalidArgument

logger = logging.getLogger(__name__)

MSG_QUERY_FAILED = "查詢失敗: {error}"


def _raise_mapped(
    exc: Exception,
    func_name: str,
    use_code_param: bool,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
) -> NoReturn:
    """Re-raise *exc* as the ToolError contract surfaced to MCP clients.

    InvalidArgument keeps its user-facing message (no generic prefix); any
    other exception becomes the generic 查詢失敗 message and, when
    *use_code_param* is set, is logged with the offending ``code`` argument.
    """
    if isinstance(exc, InvalidArgument):
        raise ToolError(str(exc)) from exc
    if use_code_param:
        code = kwargs.get("code") or (args[0] if len(args) > 0 else None)
        error_context = f" for code={code}" if code else ""
        logger.error(
            f"Error in {func_name}{error_context}: {exc}", exc_info=True
        )
    raise ToolError(MSG_QUERY_FAILED.format(error=str(exc))) from exc


def handle_api_errors(
    use_code_param: bool = False,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Wrap a tool so its exceptions surface as fastmcp ToolError.

    InvalidArgument is re-raised as ToolError with its original message (no
    generic prefix). Any other exception becomes ToolError(MSG_QUERY_FAILED) and,
    when *use_code_param* is set, is logged with the offending ``code`` argument.
    Coroutine tools get an async wrapper preserving coroutine detection.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        if inspect.iscoroutinefunction(func):

            @wraps(func)
            async def wrapper(*args: Any, **kwargs: Any) -> Any:
                try:
                    return await func(*args, **kwargs)
                except ToolError:
                    raise
                except Exception as e:
                    _raise_mapped(e, func.__name__, use_code_param, args, kwargs)

        else:

            @wraps(func)
            def wrapper(*args: Any, **kwargs: Any) -> Any:  # type: ignore[misc]
                try:
                    return func(*args, **kwargs)
                except ToolError:
                    raise
                except Exception as e:
                    _raise_mapped(e, func.__name__, use_code_param, args, kwargs)

        return wrapper

    return decorator
