"""§3d post_market_briefing 工具殼契約：註冊名、read-only annotations、錯誤契約（ToolError 不發 dict）。

工具殼為 async（编排层平行抓取），故測試亦 async（pytest asyncio_mode=auto）。
Happy path 以 stub service 驅動（不碰真實 API）。
"""

import pytest
from fastmcp.exceptions import ToolError

from bawan.briefing import tools


class _FakeRegistrar:
    def __init__(self):
        self.tool_names: list[str] = []
        self.annotations: dict[str, dict] = {}

    def tool(self, name=None, annotations=None, **kwargs):
        def deco(fn):
            self.tool_names.append(name or fn.__name__)
            self.annotations[name or fn.__name__] = annotations
            return fn

        return deco


class _StubService:
    """build_briefing 回預置 dict；記錄收到的參數。"""

    def __init__(self, raises: Exception | None = None):
        self.calls: list[dict] = []
        self._raises = raises

    async def build_briefing(self, date=None, focus=None):
        self.calls.append({"date": date, "focus": focus})
        if self._raises is not None:
            raise self._raises
        return {
            "status": "success",
            "date": "20261224",
            "sections": {"news": {"status": "success", "data": None, "note": "not_yet_published"}},
        }


def test_briefing_tool_registered_with_readonly_annotations():
    registrar = _FakeRegistrar()
    tools.register(registrar)
    assert "post_market_briefing" in registrar.tool_names
    ann = registrar.annotations["post_market_briefing"]
    assert ann["read_only_hint"] is True
    assert ann["destructive_hint"] is False
    assert ann["idempotent_hint"] is True


async def test_briefing_tool_happy_path_delegates_to_service():
    stub = _StubService()
    tools.configure(stub)
    result = await tools.post_market_briefing(date="20261224", focus=["news"])
    assert result["status"] == "success"
    assert result["date"] == "20261224"
    assert stub.calls == [{"date": "20261224", "focus": ["news"]}]


async def test_briefing_tool_error_contract_raise_tool_error():
    tools.configure(_StubService(raises=RuntimeError("boom")))
    with pytest.raises(ToolError) as exc_info:
        await tools.post_market_briefing()
    assert "boom" in str(exc_info.value)


async def test_briefing_tool_unknown_focus_raises_tool_error():
    tools.configure(_StubService(raises=ValueError("unknown section(s): ['nope']")))
    with pytest.raises(ToolError) as exc_info:
        await tools.post_market_briefing(focus=["nope"])
    assert "nope" in str(exc_info.value)


async def test_briefing_tool_requires_configure():
    tools.configure(None)  # 未 wiring → RuntimeError 映射為 ToolError（T9 契約）
    with pytest.raises(ToolError) as exc_info:
        await tools.post_market_briefing()
    assert "configure" in str(exc_info.value)
