[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [自訂模型](../06_自訂模型Pipe.md) › 台北市 YouBike 查詢

# 台北市 YouBike 查詢

出門前想知道公司附近還有沒有車。這個 **自訂模型（Pipe）** 讓你直接問「科技大樓附近有車嗎？」，它會查詢台北市的即時資料再回答。

**本章導覽** ｜ [處理流程](#處理流程) ｜ [步驟](#步驟) ｜ [讀懂程式](#讀懂程式) ｜ [資料欄位](#資料欄位) ｜ [常見問題](#常見問題)

## 處理流程

全市有上千個站點。若把全部資料交給模型，不但速度慢，也可能超過它能讀取的長度。因此程式分兩次使用模型，中間由 Python 篩選資料。

![模型先找出地點，程式篩選站點，再由模型整理回答](../images/youbike.svg)

這種先查資料、再依資料回答的做法，就是 **檢索增強生成（RAG）** 的基本概念。

## 步驟

1. 執行 `ollama list`，記下要使用的模型名稱。
2. 新增函式，名稱填入 `YouBike 查詢`。
3. 貼上下方程式碼並儲存。
4. 點選齒輪圖示，確認 `OLLAMA_MODEL` 是你已有的模型。
5. 啟用函式。
6. 在聊天畫面選擇這個模型，輸入 `科技大樓附近有 YouBike 可以借嗎？`。

```python
"""
title: 台北市 YouBike 查詢
author: 教學用
version: 1.1
requirements: pydantic
"""

import asyncio
import json
import urllib.request
from typing import Any, Callable, Optional
from pydantic import BaseModel, Field


class Pipe:
    class Valves(BaseModel):
        OLLAMA_API_URL: str = Field(
            default="http://127.0.0.1:11434/v1/chat/completions",
            description="Ollama 的對話網址",
        )
        OLLAMA_MODEL: str = Field(
            default="gemma4:31b-cloud",  # 需與 ollama list 顯示的名稱相同
            description="用於處理分析與回答的模型名稱",
        )
        YOUBIKE_URL: str = Field(
            default="https://tcgbusfs.blob.core.windows.net/dotapp/youbike/v2/youbike_immediate.json",
            description="YouBike 2.0 即時資訊開放資料網址",
        )

    def __init__(self):
        self.valves = self.Valves()

    def call_ollama(self, messages: list, temperature: float = 0.7) -> str:
        """把訊息送給 Ollama，並傳回回答"""
        payload = {
            "model": self.valves.OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "temperature": temperature
        }

        req = urllib.request.Request(
            self.valves.OLLAMA_API_URL,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result["choices"][0]["message"]["content"].strip()

    def download_stations(self) -> list:
        """下載所有站點的即時資料"""
        req = urllib.request.Request(self.valves.YOUBIKE_URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))

    async def pipe(
        self,
        body: dict,
        __user__: Optional[dict] = None,
        __event_emitter__: Optional[Callable[..., Any]] = None
    ) -> str:

        # 在畫面上顯示目前進度
        async def emit_status(msg: str, done: bool = False):
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": msg, "done": done}
                })

        messages = body.get("messages", [])
        if not messages:
            return ""

        # 取得使用者傳送的最新文字
        user_message = messages[-1].get("content", "")

        try:
            # ========================
            # 任務一：AI 提取地點關鍵字
            # ========================
            await emit_status("正在找出地點...")
            sys_prompt = (
                "請從使用者的問題中提取出一個最重要的「地點關鍵字」（例如：大安區、科技大樓、台大、延吉街、101）。"
                "規則：只需輸出關鍵字本身，**絕對不要**有任何語氣詞、標點符號或其他額外的對話文字。"
                "如果使用者的話語中沒有提到任何地點，請回傳字串：「無」。"
            )

            # to_thread 讓等待期間仍可處理其他人的對話
            keyword = await asyncio.to_thread(self.call_ollama, [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_message}
            ], 0.1)

            # 清理常見的冗餘詞彙
            keyword_clean = keyword.replace('YouBike', '').replace('2.0', '').replace('_', '').replace('附近', '').strip()

            if keyword_clean == "無" or not keyword_clean:
                await emit_status("❌ 無法辨識地點", done=True)
                return "請問您想查詢哪個地點或行政區的 YouBike 呢？（例如：請幫我查一下台大附近的 YouBike）"

            # ========================
            # 任務二：下載開放資料並過濾
            # ========================
            await emit_status(f"正在查詢「{keyword_clean}」的即時資料...")
            data = await asyncio.to_thread(self.download_stations)

            await emit_status("正在篩選站點...")
            matched_stations = []

            # 走訪所有的 JSON 站點，把符合關鍵字的留下來
            for station in data:
                if (keyword_clean in station.get("sna", "") or
                    keyword_clean in station.get("sarea", "") or
                    keyword_clean in station.get("ar", "")):
                    matched_stations.append(station)

            # 站點太多時只取前 10 站，避免超過模型能讀取的長度
            matched_stations = matched_stations[:10]

            if not matched_stations:
                await emit_status("❌ 找不到相關站點", done=True)
                return f"抱歉，我從 YouBike 資料中找不到與「{keyword_clean}」相關的站點資訊。請改用較短的地名再試一次。"

            # ========================
            # 任務三：組裝資料交給 AI 總結
            # ========================
            await emit_status("正在整理回答...")

            # 整理成文字清單，方便模型閱讀
            station_info_text = "【YouBike 即時資料清單】\n"
            for s in matched_stations:
                station_name = s.get('sna', '').replace('YouBike2.0_', '')
                station_info_text += f"- 站名：{station_name}\n"
                station_info_text += f"  地址：{s.get('sarea','')}{s.get('ar','')}\n"
                station_info_text += f"  🚲 可借車輛數：{s.get('available_rent_bikes', 0)} 輛\n"
                station_info_text += f"  🅿️ 可還空位數：{s.get('available_return_bikes', 0)} 位\n"
                station_info_text += "---\n"

            # 給模型下達最終回答指令
            final_sys_prompt = (
                "你是台北市 YouBike 查詢助理。請只根據以下提供的「YouBike 即時資料清單」，"
                "清楚回答使用者的問題，不要自行推測數字。\n"
                "重點提醒：\n"
                "1. 如果資料上顯示可借車輛為 0，請提醒使用者可能借不到車。\n"
                "2. 如果有可還空位為 0，也請提醒使用者該站已經滿了無法還車。\n"
                "3. 請用條列方式呈現。"
            )
            final_user_prompt = f"{station_info_text}\n\n[使用者的提問]：{user_message}"

            # 呼叫模型進行最終生成
            final_response = await asyncio.to_thread(self.call_ollama, [
                {"role": "system", "content": final_sys_prompt},
                {"role": "user", "content": final_user_prompt}
            ], 0.7)

            await emit_status("✅ 查詢完成！", done=True)
            return final_response

        except Exception as e:
            await emit_status("❌ 發生錯誤", done=True)
            return f"執行過程中發生系統錯誤，請稍後再試。\n錯誤細節：`{str(e)}`"
```

**預期結果**：畫面依序顯示找地點、查資料與整理回答的狀態，最後列出站名、可借車輛與可還空位。

> 預設模型名稱結尾是 `-cloud`，提問會送到 Ollama 的雲端。想在本機執行，請改填已下載的模型。

[↑ 回到本章導覽](#台北市-youbike-查詢)

## 讀懂程式

1. **找出地點**：第一次呼叫模型，要求它只回覆地點關鍵字。
2. **篩選站點**：程式比對站名、行政區與地址，最多保留 10 站。
3. **整理回答**：第二次呼叫模型，並附上篩選後的資料，要求它依資料回答。

數字來自公開資料，不是模型自行推測。模型仍可能抄錯，重要資訊請與畫面上的站點資料核對。

修改 `matched_stations[:10]` 的數字，可以改變最多顯示幾站。

## 資料欄位

資料來源：`https://tcgbusfs.blob.core.windows.net/dotapp/youbike/v2/youbike_immediate.json`

| 欄位 | 內容 |
| --- | --- |
| `sna` | 站點名稱，例如 `YouBike2.0_捷運科技大樓站` |
| `sarea` | 行政區，例如 `大安區` |
| `ar` | 地址 |
| `Quantity` | 總車位數 |
| `available_rent_bikes` | 可借車輛數 |
| `available_return_bikes` | 可還空位數 |
| `mday` | 資料更新時間 |

> 公開資料的網址與欄位可能調整。查不到資料時，請先用瀏覽器開啟網址確認內容。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 找不到相關站點 | 改用較短的地名，例如把「科技大樓捷運站出口」改成「科技大樓」 |
| 顯示連線錯誤 | 確認 Ollama 正在執行，並檢查連線網址 |
| 車輛數都是 0 | 用瀏覽器開啟資料網址，確認欄位名稱是否已更改 |

[⬅️ 串接 Gemini](./串接外部api_proxy_pipe.md) ｜ [🏠 回總覽](../README.md) ｜ [履歷表單助手 ➔](./docx檔含佔位符_template/README.md)
