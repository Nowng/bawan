"""bawan.sources.yfinance — yfinance 資料來源適配（longrange T7）。

命名註記：本套件目錄名與第三方套件 yfinance 相同（設計文件 §6.2 已接受並標註）——
函式內的 ``import yfinance`` 為絕對 import（Python 3 預設），不受本套件名影響。
yfinance 僅允許在函式內 import（spec bawan.sources.yfinance.range-fetch 契約；
模組體對 yfinance 零依賴，import 本套件不得把 yfinance 拉進 sys.modules）。
"""

from .daily_bars import (
    EmptyRangeError,
    RangeBar,
    RangeBars,
    RangeEvent,
    RangeFetchError,
    YfinanceRangeError,
    fetch_range,
)

__all__ = [
    "EmptyRangeError",
    "RangeBar",
    "RangeBars",
    "RangeEvent",
    "RangeFetchError",
    "YfinanceRangeError",
    "fetch_range",
]
