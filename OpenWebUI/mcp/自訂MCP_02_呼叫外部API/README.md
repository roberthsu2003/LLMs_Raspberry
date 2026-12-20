[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › 自訂 02 呼叫外部 API

**學習進度** ｜ [自訂 00 認識 FastMCP](../自訂MCP_00_認識FastMCP.md) ｜ [自訂 01 第一個自訂工具](../自訂MCP_01_第一個自訂工具/README.md) ｜ **自訂 02 呼叫外部 API** ｜ [自訂 03 整合資料庫](../自訂MCP_03_整合資料庫/README.md) ｜ [自訂 04 部署與維護](../自訂MCP_04_整合mcpo部署/README.md) ｜ [規劃 選擇 MCP 架構](../MCP_Server_架構規劃.md)

# 自訂 02 呼叫外部 API

**本章導覽** ｜ [認識範例檔](#認識範例檔) ｜ [在本機測試](#在本機測試) ｜ [讀懂程式](#讀懂程式) ｜ [在 Open WebUI 使用](#在-open-webui-使用) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

業務同事每天出門前都要查各地天氣。本章製作天氣工具，由程式向 Open-Meteo 的 **應用程式介面（API）** 取得即時資料，再由模型整理成容易閱讀的回答。

![使用者詢問高雄天氣，模型呼叫 get_weather，工具向 Open-Meteo 取得資料後交給模型整理回答](../images/weather-tool.svg)

Open-Meteo 的免費服務不需要註冊或金鑰（Key），適合練習。商業用途請先確認[使用條款](https://open-meteo.com/en/terms)。

## 認識範例檔

| 檔案 | 用途 |
| --- | --- |
| [`server.py`](./範例檔/mcpo-custom/server.py) | 天氣查詢工具 |
| [`test_tools.py`](./範例檔/mcpo-custom/test_tools.py) | 查詢台北與高雄，確認連線正常 |
| [`requirements.txt`](./範例檔/mcpo-custom/requirements.txt) | 比上一章多了負責連線的 `requests` |
| [`docker-compose.yml`](./範例檔/docker-compose.yml) | 部署到 Docker |

## 在本機測試

1. 從專案根目錄進入程式資料夾。

```bash
cd OpenWebUI/mcp/自訂MCP_02_呼叫外部API/範例檔/mcpo-custom
```

2. 依照 [uv 開發環境](./uv開發環境.md)安裝套件並啟用環境。
3. 執行測試。

```bash
python test_tools.py
```

**預期結果**：顯示台北與高雄的資料，格式類似 `台北目前氣溫約26.4°C,天氣代碼3`。數值會隨查詢時間改變。

## 讀懂程式

完整內容在 [`server.py`](./範例檔/mcpo-custom/server.py)，可分成四個部分。

**一、準備城市座標**。Open-Meteo 使用經緯度查詢，`CITY_MAP` 負責把城市名稱換成座標。

```python
CITY_MAP = {
    "台北": (25.0330, 121.5654),
    "高雄": (22.6272, 120.3014),
}
```

**二、說明工具用途**。範例在函式說明中列出支援的城市，模型才知道可以填入哪些名稱。

**三、取得資料**。

```python
response = requests.get(url, timeout=10)
response.raise_for_status()
data = response.json()
```

- `timeout=10` 表示最多等待 10 秒，避免網站沒有回應時一直等下去。
- `raise_for_status()` 在網站傳回錯誤時停止，避免把錯誤頁面當成天氣資料。

**四、處理錯誤**。

```python
except requests.Timeout:
    return "查詢逾時，請稍後再試"
except requests.RequestException as e:
    # 只回傳錯誤類型，避免網址中的金鑰出現在對話裡
    return f"無法取得天氣資料（{type(e).__name__}）"
```

傳回清楚的文字後，模型就能向使用者說明狀況，而不會自行編造天氣。

## 在 Open WebUI 使用

1. 在 Raspberry Pi 進入 `docker-compose.yml` 所在的 `範例檔` 資料夾。
2. 啟動天氣工具。

```bash
docker compose up -d --build mcpo-weather
```

3. 開啟 `http://<樹莓派IP>:8001/docs`，確認列出 `/get_weather`。
4. 在 Open WebUI 的 **管理員控制台 → 設定 → 外掛功能** 新增類型為 `OpenAPI` 的連線。橋接網路（Bridge Network）填入 `http://mcpo-weather:8000`，主機網路填入 `http://127.0.0.1:8001`。
5. 開啟新對話並啟用工具，輸入 `我今天要去高雄拜訪客戶，請用工具查詢當地天氣。`

**預期結果**：工具呼叫紀錄顯示 `get_weather`，參數為 `高雄`，回答的氣溫與紀錄相同。

## 自己改改看

模型可能誤解天氣代碼。請在程式中將代碼換成中文。

1. 在 `CITY_MAP` 下方加入對照表。

```python
WEATHER_TEXT = {
    0: "晴朗",
    1: "大致晴朗",
    2: "局部多雲",
    3: "陰天",
    45: "有霧",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    95: "雷雨",
}
```

2. 將回傳文字改成下列內容。

```python
return f"{city}目前氣溫約{temperature}°C，天氣{WEATHER_TEXT.get(desc, f'代碼 {desc}')}"
```

3. 再次執行 `python test_tools.py`，確認天氣以中文顯示。沒有列入的代碼會顯示原本的數字，可依 [Open-Meteo 文件](https://open-meteo.com/en/docs)補齊。
4. 重新執行 `docker compose up -d --build mcpo-weather`。

<details>
<summary>改用需要金鑰的天氣服務</summary>

金鑰不可寫在 `server.py`，請放進 `.env`，再由 Docker Compose 傳入容器（Container）。

1. 執行 `cp .env.example .env`，在 `.env` 加入 `WEATHER_API_KEY=你的金鑰`。
2. 在 `docker-compose.yml` 的 `mcpo-weather` 下方加入設定。

```yaml
    environment:
      WEATHER_API_KEY: ${WEATHER_API_KEY}
```

3. 在程式中讀取金鑰，並先檢查是否已設定。

```python
import os

API_KEY = os.environ.get("WEATHER_API_KEY", "")


@mcp.tool()
def get_weather_pro(city: str) -> str:
    """使用需要金鑰的服務查詢天氣。"""
    if not API_KEY:
        return "尚未設定 WEATHER_API_KEY"
    # 依服務的文件呼叫 API
    return "請在此加入查詢程式"
```

有些服務把金鑰放在網址中，錯誤訊息可能包含完整網址。請沿用範例的寫法，只傳回錯誤類型。

</details>

[↑ 回到本章導覽](#自訂-02-呼叫外部-api)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `不支援的城市` | 使用 `CITY_MAP` 內的名稱。範例使用「台北」，不是「臺北」或「台北市」 |
| `查詢逾時` 或 `無法取得天氣資料` | 確認 Raspberry Pi 能連上網際網路，稍後再試 |
| 回答與工具結果不同 | 展開工具呼叫紀錄核對，並要求模型只依工具結果回答 |

更多檢查方式請看[除錯與測試](./Debug與測試.md)。

## 自我檢核

- 查詢台北與高雄都能取得氣溫。
- 查詢範例不支援的「東京」時，會看到清楚的說明。
- 能指出金鑰應該放在哪裡。

[⬅️ 自訂 01 第一個自訂工具](../自訂MCP_01_第一個自訂工具/README.md) ｜ [🏠 回總覽](../README.md) ｜ [自訂 03 整合資料庫 ➔](../自訂MCP_03_整合資料庫/README.md)
