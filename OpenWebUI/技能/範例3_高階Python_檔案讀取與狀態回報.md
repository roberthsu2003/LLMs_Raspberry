[課程總覽](../../README.md) › [Open WebUI 總覽](../README.md) › [08 技能](./README.md) › 範例三：讀取 CSV

**技能範例** ｜ [範例一：常用提示詞](./範例1_基礎Prompt_無程式碼.md) ｜ [會議記錄技能](./open-webui_skill範例.md) ｜ [辦公室技能清單](./最常用skill清單.md) ｜ [讀取上傳檔案](./如何讓skill讀取使用者上傳檔案.md) ｜ [範例二：精準計算機](./範例2_基礎Python工具_計算機.md) ｜ **範例三：讀取 CSV**

# 範例三：讀取 CSV

**本章導覽** ｜ [建立工具](#建立工具) ｜ [測試工具](#測試工具) ｜ [讀懂重點](#讀懂重點) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

請模型加總 CSV 的金額時，它可能漏掉幾列或算錯。這個工具會真正開啟上傳的檔案，由 Python 統計，並在處理時顯示進度。

![使用者上傳 CSV，工具從 __files__ 取得路徑，讀取並統計，同時回報進度](../images/csv-tool.svg)

## 建立工具

1. 到「**工作區 → 工具**」，新增一個工具。
2. 貼上 [csv_summary_tool.py](../工具範例/csv_summary_tool.py) 的完整內容。
3. 確認名稱與說明，再儲存。

<details>
<summary>查看完整程式碼</summary>

```python
"""
title: CSV 欄位統計
description: 讀取使用者上傳的 CSV，計算筆數與數字欄位的總和、平均
version: 2.0.0
"""

import asyncio
import csv
from pathlib import Path
from typing import Awaitable, Callable

MAX_BYTES = 5 * 1024 * 1024


class Tools:
    async def summarize_csv(
        self,
        __files__: list[dict] | None = None,
        __event_emitter__: Callable[[dict], Awaitable[None]] | None = None,
    ) -> str:
        """
        讀取使用者在對話中上傳的 CSV，統計資料筆數，以及每個數字欄位的總和與平均。
        """
        files = [f for f in (__files__ or []) if self._name(f).lower().endswith(".csv")]
        if not files:
            return "沒有找到 CSV 檔案。請先上傳副檔名為 .csv 的檔案。"

        results = []
        for item in files:
            name = self._name(item)
            await self._status(__event_emitter__, f"正在讀取 {name}", False)
            try:
                # 讀檔放到另一個執行緒，避免其他使用者跟著等待。
                results.append(await asyncio.to_thread(self._summarize, name, item))
            except (OSError, KeyError, TypeError, ValueError, csv.Error) as error:
                results.append(f"{name}：無法讀取（{type(error).__name__}）")

        await self._status(__event_emitter__, f"已處理 {len(files)} 個檔案", True)
        return "\n\n".join(results)

    def _name(self, item: dict) -> str:
        return item.get("name") or (item.get("file") or {}).get("filename") or ""

    async def _status(self, emitter, text: str, done: bool) -> None:
        if emitter:
            await emitter({"type": "status", "data": {"description": text, "done": done}})

    def _summarize(self, name: str, item: dict) -> str:
        path = Path(item["file"]["path"])
        if path.stat().st_size > MAX_BYTES:
            return f"{name}：檔案超過 5 MB，請先縮小資料範圍。"

        # utf-8-sig 可同時讀取一般 UTF-8，以及 Excel 另存的 CSV UTF-8。
        with path.open(encoding="utf-8-sig", newline="") as source:
            rows = list(csv.DictReader(source))
        if not rows:
            return f"{name}：沒有資料列。"

        lines = [f"{name}：共 {len(rows)} 筆資料"]
        for column in rows[0]:
            numbers = self._numbers(rows, column)
            if numbers:
                total = sum(numbers)
                lines.append(f"- {column}：總和 {total:,.2f}，平均 {total / len(numbers):,.2f}")
        return "\n".join(lines)

    def _numbers(self, rows: list[dict], column: str) -> list[float]:
        # 只有整欄都是數字時才統計，空白儲存格略過。
        numbers = []
        for row in rows:
            text = (row[column] or "").replace(",", "").strip()
            if not text:
                continue
            try:
                numbers.append(float(text))
            except ValueError:
                return []
        return numbers
```

</details>

## 測試工具

1. 下載 [sales.csv](../工具範例/sales.csv)。內容是四筆虛構銷售資料。

```csv
日期,商品,數量,金額
2026-12-01,咖啡豆,3,1350
2026-12-02,濾紙,10,500
2026-12-03,手沖壺,1,"1,280"
2026-12-04,咖啡豆,2,900
```

2. 開啟新對話，在「**+**」選單開啟這個工具。
3. 上傳 `sales.csv`，等待處理完成。
4. 輸入「請用工具統計這個檔案，金額總共多少？」。

**預期結果**：先出現「正在讀取 sales.csv」，完成後顯示「已處理 1 個檔案」。回答的金額總和是 `4,030`，平均是 `1,007.50`。

5. 開啟另一個新對話，不上傳檔案，直接要求統計。

**預期結果**：回答提醒先上傳 CSV。

## 讀懂重點

### 取得檔案

Open WebUI 自動傳入 `__files__`。程式先檢查副檔名，再從 `item["file"]["path"]` 開啟檔案。模型不能指定路徑，因此無法藉此讀取伺服器（Server）上的其他檔案。

### 回報進度

```python
await emitter({"type": "status", "data": {"description": "正在讀取", "done": False}})
```

- `description` 是顯示在回答上方的文字。
- `done` 為 `False` 時表示仍在處理，完成後一定要送出 `True`。

### 處理不同情況

| 情況 | 做法 |
| --- | --- |
| Excel 另存的 CSV | 使用 `utf-8-sig`，避免第一個欄位名稱出現多餘符號 |
| 金額包含逗號，例如 `1,280` | 計算前移除千分位符號 |
| 整欄不是數字 | 略過該欄 |
| 檔案超過 5 MB | 停止處理，請使用者縮小範圍 |
| 檔案損壞或編碼不同 | 回傳說明，繼續處理其他檔案 |

## 自己改改看

讓工具同時列出每個數字欄位的最大值。

<details>
<summary>查看參考答案</summary>

把 `_summarize` 中加入統計結果的那一行，換成以下內容：

```python
                lines.append(
                    f"- {column}：總和 {total:,.2f}，平均 {total / len(numbers):,.2f}，"
                    f"最大值 {max(numbers):,.2f}"
                )
```

`sales.csv` 的金額最大值是 `1,350.00`。

</details>

[↑ 回到本章導覽](#範例三讀取-csv)

## 常見問題

| 狀況 | 處理方式 |
| --- | --- |
| 顯示沒有找到 CSV | 檢查副檔名，並確認檔案已處理完成 |
| 顯示 `UnicodeDecodeError` | 在 Excel 另存新檔，類型選擇「CSV UTF-8（逗號分隔）」 |
| 顯示 `FileNotFoundError` | 可能使用雲端儲存，或原始檔案已刪除 |
| 模型直接回答，沒有使用工具 | 在問題中寫明「請用工具統計」，並確認已開啟工具 |

## 自我檢核

- [ ] 統計結果與預期相同。
- [ ] 能看到開始與完成的進度文字。
- [ ] 能說明為什麼不讓模型填寫檔案路徑。

---

[⬅️ 範例二：精準計算機](./範例2_基礎Python工具_計算機.md) ｜ [🏠 回技能總覽](./README.md) ｜ [應用範例 ➔](../OpenWebUI應用.md)
