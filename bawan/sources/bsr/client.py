"""BSR 券商分點買賣日報表 client — ASP.NET WebForms＋驗證碼，按需抓當日 CSV。

``GET https://bsr.twse.com.tw/bshtm/bsMenu.aspx`` 是查詢表單；每個 attempt 都要全新
session：解析 hidden ViewState 欄位＋ ``CaptchaImage.aspx?guid=<uuid>``（ddddocr OCR，
lazy import＋process-level 快取），再 ``POST`` 回去（``TextBox_Stkno``／
``CaptchaControl1``／``RadioButton_Normal``／``btnOK=查詢``）。回應四分岐
（spec ``bawan.sources.bsr.client.response-classification``）：

1. ``#HyperLink_DownloadCSV`` href → 下載 CSV（UTF-8 BOM，以 utf-8-sig 解碼）；
2. ``#Label_ErrorMsg`` 含「查無資料」→ NO_DATA（回 None；一般交易模式僅最新營業日，
   不 retry、不快取）；
3. 驗證碼錯誤字樣、或無下載連結也無錯誤字（舊 session silent-fail，實測 13314B）
   → 可 retry（新 session）；
4. ``requests.RequestException`` transient → 可 retry。

預算（spec ``bawan.sources.bsr.client.retry-budget``）：至多 6 attempts、間隔至少
1 秒遞增；耗盡 → ``UpstreamUnavailable``（訊息含次數＋最後原因）。

Provenance: ported from xingting1026/stockautofetch fetch.py（MIT）；probe 實證
2026-12-31（設計文件 docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md）。
ddddocr 絕不在模組頂層 import — 本模組必須能在無 ``[brokerflow]`` extra 時import。
"""

import logging
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup, Tag

from ...platform.errors import UpstreamUnavailable

logger = logging.getLogger(__name__)

MENU_URL = "https://bsr.twse.com.tw/bshtm/bsMenu.aspx"
_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
_TIMEOUT = 15  # seconds per HTTP request（spec: normal-day-fetch）
_MAX_ATTEMPTS = 6  # spec: retry-budget — at most 6 attempts, ≥1s growing gaps
_CAPTCHA_RE = re.compile(r"[0-9A-Za-z]{5}")
_NO_DATA_MARKER = "查無資料"
_REQUIRED_HIDDEN = ("__VIEWSTATE", "__VIEWSTATEGENERATOR", "__EVENTVALIDATION")

_OCR_INSTANCE = None  # process-level cache（spec: normal-day-fetch）


def _get_ocr():
    """ddddocr instance — lazy import（``[brokerflow]`` extra）＋process-level 快取。"""
    global _OCR_INSTANCE
    if _OCR_INSTANCE is None:
        import ddddocr

        _OCR_INSTANCE = ddddocr.DdddOcr(show_ad=False)
    return _OCR_INSTANCE


class _Retryable(Exception):
    """An attempt outcome the retry budget covers; carries the human-readable reason."""

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


def _str_attr(tag: Tag, name: str) -> str:
    """bs4 attribute as plain str — multi-valued attrs (class/rel…) arrive as lists."""
    value = tag.get(name)
    return value if isinstance(value, str) else ""


class BsrClient:
    """Fetches 券商分點買賣日報表 CSVs — one fresh BSR session per attempt."""

    def __init__(self, session_factory=None, sleeper=None, ocr=None):
        self._session_factory = session_factory or requests.Session
        self._sleeper = sleeper or time.sleep
        self._ocr = ocr

    def fetch_normal_csv(self, stock_id: str) -> str | None:
        """一般交易模式的當日 CSV 文字（BOM 已 stripped）；查無資料 → None。

        Raises:
            UpstreamUnavailable: retry budget（6 attempts）耗盡；訊息含 attempt
                次數與最後失敗原因（spec: retry-budget）。
        """
        last_reason = "unknown"
        for attempt in range(1, _MAX_ATTEMPTS + 1):
            try:
                return self._attempt(stock_id)
            except _Retryable as exc:
                last_reason = exc.reason
            except requests.RequestException as exc:
                last_reason = f"network transient: {exc!r}"
            logger.debug("BSR attempt %d/%d failed: %s", attempt, _MAX_ATTEMPTS, last_reason)
            if attempt < _MAX_ATTEMPTS:
                self._sleeper(float(attempt))  # ≥1s, growing（spec: retry-budget）
        raise UpstreamUnavailable(
            f"BSR 抓取失敗：{_MAX_ATTEMPTS} 次嘗試耗盡；最後原因：{last_reason}"
        )

    def _ocr_instance(self):
        if self._ocr is None:
            self._ocr = _get_ocr()
        return self._ocr

    def _attempt(self, stock_id: str) -> str | None:
        """One full session: menu → captcha → OCR → POST → classify。Raises _Retryable."""
        session = self._session_factory()
        session.headers.update({"Referer": MENU_URL, "User-Agent": _USER_AGENT})

        menu = BeautifulSoup(session.get(MENU_URL, timeout=_TIMEOUT).text, "html.parser")
        hidden = {
            name: _str_attr(el, "value")
            for el in menu.find_all("input", {"type": "hidden"})
            if (name := _str_attr(el, "name"))
        }
        missing = [name for name in _REQUIRED_HIDDEN if name not in hidden]
        if missing:
            raise _Retryable(f"menu page missing hidden inputs: {missing}")

        img = next(
            (el for el in menu.find_all("img") if "CaptchaImage" in _str_attr(el, "src")),
            None,
        )
        if img is None:
            raise _Retryable("menu page missing captcha image")
        captcha_url = urljoin(MENU_URL, _str_attr(img, "src"))
        captcha_bytes = session.get(captcha_url, timeout=_TIMEOUT).content

        code = self._ocr_instance().classification(captcha_bytes)
        if not _CAPTCHA_RE.fullmatch(code or ""):
            raise _Retryable(f"OCR miss: {code!r}")  # spec: exactly 5 alphanumeric chars

        post_data = dict(hidden)
        post_data.update(
            {
                "TextBox_Stkno": stock_id,
                "CaptchaControl1": code,
                "RadioButton_Normal": "RadioButton_Normal",
                "btnOK": "查詢",
            }
        )
        page = BeautifulSoup(
            session.post(
                MENU_URL,
                data=post_data,
                timeout=_TIMEOUT,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            ).text,
            "html.parser",
        )

        link = page.find(id="HyperLink_DownloadCSV")
        href = _str_attr(link, "href") if link is not None else ""
        if href:
            csv = session.get(urljoin(MENU_URL, href), timeout=_TIMEOUT)
            csv.raise_for_status()  # non-2xx → HTTPError（⊂ RequestException）→ 上層 retry
            return csv.content.decode("utf-8-sig")  # spec: CSV decoded as utf-8-sig

        # find(id=…) — 實站是 <span>、probe fixture 是 <label>，不限 tag。
        error = page.find(id="Label_ErrorMsg")
        error_text = error.get_text(strip=True) if error is not None else ""
        if _NO_DATA_MARKER in error_text:
            return None  # 查無資料 — 不 retry、不耗預算（spec: response-classification）
        if error_text:
            raise _Retryable(f"error page: {error_text}")
        raise _Retryable("POST 回應無下載連結（silent-fail）")
