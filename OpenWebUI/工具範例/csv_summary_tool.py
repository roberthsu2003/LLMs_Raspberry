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
