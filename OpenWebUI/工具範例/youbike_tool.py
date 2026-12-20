"""
title: 臺北市 YouBike 即時查詢
description: 依站名、行政區或地址查詢 YouBike 2.0 的可借車輛與可還空位
version: 2.0.0
"""

import asyncio

import requests
from pydantic import BaseModel, Field

API_URL = "https://tcgbusfs.blob.core.windows.net/dotapp/youbike/v2/youbike_immediate.json"


class Tools:
    class Valves(BaseModel):
        max_results: int = Field(default=5, ge=1, le=20, description="每次最多列出幾個站點")
        timeout: int = Field(default=10, ge=1, le=60, description="等待資料的秒數上限")

    def __init__(self):
        self.valves = self.Valves()

    async def find_youbike_stations(self, keyword: str) -> str:
        """
        查詢臺北市 YouBike 2.0 站點目前可借的車輛與可還的空位。

        :param keyword: 站名、行政區或路名的一部分，例如「科技大樓」或「大安區」
        """
        keyword = keyword.strip()
        if not keyword:
            return "請提供站名、行政區或路名，例如「大安區」。"

        try:
            # requests 會等待網路回應，放到另一個執行緒，避免其他使用者跟著等待。
            stations = await asyncio.to_thread(self._fetch)
        except (requests.RequestException, ValueError):
            return "目前無法取得 YouBike 資料，請稍後再試。"

        matches = [
            s for s in stations
            if any(keyword in s.get(field, "") for field in ("sna", "sarea", "ar"))
        ]
        if not matches:
            return f"找不到包含「{keyword}」的站點。"

        shown = matches[: self.valves.max_results]
        lines = [f"符合「{keyword}」的站點共 {len(matches)} 個，列出 {len(shown)} 個："]
        for s in shown:
            name = s["sna"].replace("YouBike2.0_", "")
            if s.get("act") != "1":
                lines.append(f"- {name}（{s['sarea']}）：暫停服務")
                continue
            lines.append(
                f"- {name}（{s['sarea']}）：可借 {s['available_rent_bikes']} 輛，"
                f"可還 {s['available_return_bikes']} 位，更新時間 {s['mday']}"
            )
        return "\n".join(lines)

    def _fetch(self) -> list[dict]:
        response = requests.get(API_URL, timeout=self.valves.timeout)
        response.raise_for_status()
        return response.json()
