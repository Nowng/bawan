"""BSR client unit tests — offline: fake sessions, fake OCR, zero network.

Specs: bawan.sources.bsr.client.normal-day-fetch / .response-classification / .retry-budget
Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §6.1
Live-probed 2026-12-30 (2330 normal): menu page carries hidden inputs + captcha guid;
POST answers 查無資料 (NO_DATA, non-retryable), captcha errors, or a silent-fail page
(no download link, no error text — stale-session mode) that must be retried with a
brand-new session. OCR must yield exactly 5 alphanumeric characters.
"""

import importlib
import sys
import types

import pytest

requests = pytest.importorskip("requests")
bs4 = pytest.importorskip("bs4")  # noqa: F841 — client needs bs4 at import time

from bawan.platform.errors import UpstreamUnavailable  # noqa: E402

MENU_URL = "https://bsr.twse.com.tw/bshtm/bsMenu.aspx"
CSV_URL_MARK = "DownloadCSV.aspx"

MENU_HTML = """<html><body><form method="post" action="bsMenu.aspx">
<input type="hidden" name="__VIEWSTATE" id="__VIEWSTATE" value="/wL1vsVA">
<input type="hidden" name="__VIEWSTATEGENERATOR" id="__VIEWSTATEGENERATOR" value="1A2B3C4D">
<input type="hidden" name="__EVENTVALIDATION" id="__EVENTVALIDATION" value="ev789/">
<input type="text" name="TextBox_Stkno" value="">
<img id="imgCaptcha" src="CaptchaImage.aspx?guid=guid-abc-123" alt="captcha">
</form></body></html>"""

CAPTCHA_IMG = b"\x89PNG\r\n\x1a\n-fake-image-bytes"

SUCCESS_POST_HTML = f"""<html><body>
<a id="HyperLink_DownloadCSV" href="{CSV_URL_MARK}?stkno=2330&amp;mode=1">下載CSV</a>
</body></html>"""

NODATA_POST_HTML = """<html><body>
<label id="Label_ErrorMsg">查無資料</label>
</body></html>"""

CAPTCHA_ERR_POST_HTML = """<html><body>
<label id="Label_ErrorMsg">驗證碼錯誤，請再試一次</label>
</body></html>"""

SILENT_FAIL_POST_HTML = """<html><body>
<table><tr><td>2330</td><td>（無下載連結、無錯誤文字——舊 session silent-fail 實證模式）</td></tr></table>
</body></html>"""

CSV_RAW_TEXT = "\ufeff2330\n序號,券商,價格,買進股數,賣出股數\n1,第一金,2130.00,100,200\n"
CSV_BYTES = CSV_RAW_TEXT.encode("utf-8")  # server bytes carry the UTF-8 BOM
CSV_TEXT = CSV_RAW_TEXT.removeprefix("\ufeff")  # utf-8-sig decode strips the BOM


class FakeResponse:
    def __init__(self, content: bytes = b"", status: int = 200, headers: dict | None = None):
        self.content = content
        self.status_code = status
        self.headers = headers or {}

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code} for response", response=self)

    @property
    def text(self) -> str:
        return self.content.decode("utf-8", errors="ignore")


MENU_RESP = FakeResponse(MENU_HTML.encode("utf-8"))
CAPTCHA_RESP = FakeResponse(CAPTCHA_IMG)
CSV_RESP = FakeResponse(CSV_BYTES)


class FakeSession:
    """Scripted session: dict of method → [(url substring, response-or-exception)]."""

    def __init__(self, script: dict):
        self.script = script
        self.headers: dict = {}
        self.gets: list = []
        self.posts: list = []

    def _respond(self, method: str, url: str):
        for mark, resp in self.script.get(method, []):
            if mark in url:
                if isinstance(resp, Exception):
                    raise resp
                return resp
        raise AssertionError(f"unexpected {method} URL: {url}")

    def get(self, url, timeout=None, **kw):
        self.gets.append((url, timeout))
        return self._respond("get", url)

    def post(self, url, data=None, timeout=None, headers=None, **kw):
        self.posts.append((url, data, timeout, headers))
        return self._respond("post", url)


class ScriptedSessionFactory:
    """Returns a fresh FakeSession per call, consuming `scripts` in order
    (the last script repeats for every further call)."""

    def __init__(self, *scripts: dict):
        self.scripts = list(scripts) or [{}]
        self.sessions: list[FakeSession] = []

    def __call__(self) -> FakeSession:
        script = self.scripts[min(len(self.sessions), len(self.scripts) - 1)]
        session = FakeSession(script)
        self.sessions.append(session)
        return session


SUCCESS_SCRIPT = {
    "get": [("bsMenu.aspx", MENU_RESP), ("CaptchaImage", CAPTCHA_RESP), (CSV_URL_MARK, CSV_RESP)],
    "post": [("bsMenu.aspx", FakeResponse(SUCCESS_POST_HTML.encode("utf-8")))],
}


def silent_script(post_html: str) -> dict:
    return {
        "get": [("bsMenu.aspx", MENU_RESP), ("CaptchaImage", CAPTCHA_RESP)],
        "post": [("bsMenu.aspx", FakeResponse(post_html.encode("utf-8")))],
    }


class FakeOcr:
    def __init__(self, *texts):
        self.texts = list(texts)
        self.calls = 0

    def classification(self, image_bytes: bytes) -> str:
        self.calls += 1
        return self.texts[min(self.calls - 1, len(self.texts) - 1)]


def make_client(monkeypatch, scripts, ocr_texts=("Ab3dE",), ocr=None):
    from bawan.sources.bsr import client as mod

    factory = ScriptedSessionFactory(*scripts)
    delays: list[float] = []
    client = mod.BsrClient(
        session_factory=factory,
        sleeper=delays.append,
        ocr=ocr if ocr is not None else FakeOcr(*ocr_texts),
    )
    return mod, client, factory, delays


def test_happy_path_fetches_csv_with_probe_faithful_form(monkeypatch):
    mod, client, factory, delays = make_client(monkeypatch, [SUCCESS_SCRIPT])
    result = client.fetch_normal_csv("2330")
    assert result == CSV_TEXT  # utf-8-sig decode strips the BOM
    assert len(factory.sessions) == 1
    assert delays == []
    session = factory.sessions[0]
    assert session.headers.get("Referer") == MENU_URL
    assert session.headers.get("User-Agent")
    menu_get, captcha_get, csv_get = session.gets
    assert menu_get[0] == MENU_URL and menu_get[1] == 15
    assert "CaptchaImage.aspx?guid=guid-abc-123" in captcha_get[0] and captcha_get[1] == 15
    assert csv_get[0].startswith("https://bsr.twse.com.tw/bshtm/") and csv_get[1] == 15
    post_url, post_data, post_timeout, post_headers = session.posts[0]
    assert post_url == MENU_URL and post_timeout == 15
    assert post_headers["Content-Type"] == "application/x-www-form-urlencoded"
    for key, value in {
        "__VIEWSTATE": "/wL1vsVA",
        "__VIEWSTATEGENERATOR": "1A2B3C4D",
        "__EVENTVALIDATION": "ev789/",
        "TextBox_Stkno": "2330",
        "CaptchaControl1": "Ab3dE",
        "RadioButton_Normal": "RadioButton_Normal",
        "btnOK": "查詢",
    }.items():
        assert post_data[key] == value, key


def test_no_data_returns_none_without_retry_or_delay(monkeypatch):
    mod, client, factory, delays = make_client(monkeypatch, [silent_script(NODATA_POST_HTML)])
    assert client.fetch_normal_csv("2330") is None
    assert len(factory.sessions) == 1  # NO_DATA consumes no retry budget
    assert delays == []


@pytest.mark.parametrize(
    "failing_html, marker",
    [
        (SILENT_FAIL_POST_HTML, "silent-fail"),
        (CAPTCHA_ERR_POST_HTML, "驗證碼"),
    ],
)
def test_retryable_post_page_retries_with_fresh_session(monkeypatch, failing_html, marker):
    mod, client, factory, delays = make_client(
        monkeypatch, [silent_script(failing_html), SUCCESS_SCRIPT]
    )
    assert client.fetch_normal_csv("2330") == CSV_TEXT
    assert len(factory.sessions) == 2  # brand-new session per attempt
    assert factory.sessions[0] is not factory.sessions[1]
    assert delays == [1.0]  # ≥1s before the retry


@pytest.mark.parametrize("miss_text", ["abc", "Ab3d-", "123456", ""])
def test_ocr_miss_is_retryable(monkeypatch, miss_text):
    mod, client, factory, delays = make_client(
        monkeypatch,
        [
            {
                "get": [("bsMenu.aspx", MENU_RESP), ("CaptchaImage", CAPTCHA_RESP)],
                "post": [("bsMenu.aspx", FakeResponse(SUCCESS_POST_HTML.encode("utf-8")))],
            },
            SUCCESS_SCRIPT,
        ],
        ocr_texts=(miss_text, "Ab3dE"),
    )
    assert client.fetch_normal_csv("2330") == CSV_TEXT
    assert len(factory.sessions) == 2


def test_network_transient_is_retryable(monkeypatch):
    boom = silent_script(SILENT_FAIL_POST_HTML)
    boom["get"] = [
        ("bsMenu.aspx", requests.ConnectionError("connection reset")),
        ("CaptchaImage", CAPTCHA_RESP),
    ]
    mod, client, factory, delays = make_client(monkeypatch, [boom, SUCCESS_SCRIPT])
    assert client.fetch_normal_csv("2330") == CSV_TEXT
    assert len(factory.sessions) == 2


def test_csv_download_http_error_is_retryable(monkeypatch):
    # Non-2xx on the CSV download must not silently yield error-body bytes as "CSV"
    # (m4): raise_for_status → HTTPError (⊂ RequestException) → retryable, fresh session.
    bad_csv_script = {
        "get": [
            ("bsMenu.aspx", MENU_RESP),
            ("CaptchaImage", CAPTCHA_RESP),
            (CSV_URL_MARK, FakeResponse(b"<html>500 Internal Server Error</html>", status=500)),
        ],
        "post": [("bsMenu.aspx", FakeResponse(SUCCESS_POST_HTML.encode("utf-8")))],
    }
    mod, client, factory, delays = make_client(monkeypatch, [bad_csv_script, SUCCESS_SCRIPT])
    assert client.fetch_normal_csv("2330") == CSV_TEXT
    assert len(factory.sessions) == 2  # brand-new session per attempt
    assert delays == [1.0]


def test_budget_exhaustion_raises_with_attempts_and_last_reason(monkeypatch):
    mod, client, factory, delays = make_client(monkeypatch, [silent_script(SILENT_FAIL_POST_HTML)])
    with pytest.raises(UpstreamUnavailable) as excinfo:
        client.fetch_normal_csv("2330")
    message = str(excinfo.value)
    assert "6" in message  # attempt count
    assert "silent-fail" in message or "下載連結" in message  # last failure reason
    assert len(factory.sessions) == 6
    assert delays == [1.0, 2.0, 3.0, 4.0, 5.0]  # increasing, ≥1s between attempts


def test_module_import_does_not_need_ddddocr(monkeypatch):
    # ddddocr is an optional extra: importing the client module must not require it.
    monkeypatch.setitem(sys.modules, "ddddocr", None)  # `import ddddocr` → ImportError
    from bawan.sources.bsr import client as mod

    importlib.reload(mod)  # module body re-executes; must survive without ddddocr


def test_ocr_instance_is_process_level_cached(monkeypatch):
    inits: list = []

    fake_mod = types.ModuleType("ddddocr")

    class FakeDdddOcr:
        def __init__(self, show_ad=False):
            inits.append(show_ad)

        def classification(self, image_bytes: bytes) -> str:
            return "Ab3dE"

    fake_mod.DdddOcr = FakeDdddOcr
    monkeypatch.setitem(sys.modules, "ddddocr", fake_mod)
    from bawan.sources.bsr import client as mod

    importlib.reload(mod)  # reset the module-level cache
    first = mod._get_ocr()
    second = mod._get_ocr()
    assert first is second
    assert len(inits) == 1
