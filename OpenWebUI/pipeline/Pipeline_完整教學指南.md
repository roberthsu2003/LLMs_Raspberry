[課程總覽](../../README.md) › [流程設計總覽](./README.md) › 05 舊程式對照與常見問題

**學習進度** ｜ [00 認識流程與相容介面](./Pipeline_00_認識Pipeline/README.md) ｜ [01 第一個多步驟流程](./Pipeline_01_第一個Pipeline/README.md) ｜ [02 停用舊服務並保留對外連線](./Pipeline_02_整合Cloudflare/README.md) ｜ [03 改寫維基百科流程](./Pipeline_03_程式碼實作/README.md) ｜ [04 測試與除錯](./Pipeline_測試與Debug.md) ｜ **05 舊程式對照與常見問題**

# 05 舊程式對照與常見問題

**本章導覽** ｜ [先判斷程式類型](#先判斷程式類型) ｜ [改寫自訂模型](#改寫自訂模型) ｜ [改寫過濾器](#改寫過濾器) ｜ [改寫多模型程式](#改寫多模型程式) ｜ [搬移設定與套件](#搬移設定與套件) ｜ [讓其他系統使用流程](#讓其他系統使用流程) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

手上有舊的 Pipeline 程式時，多數內容都能沿用，主要修改類別名稱、參數與安裝位置。本章提供三種程式的對照，以及搬移時常見的問題。

新程式的完整範例，請看[維基百科流程](./Pipeline_03_程式碼實作/README.md)。停用伺服器（Server）的步驟，請看[第 02 章](./Pipeline_02_整合Cloudflare/README.md)。

## 先判斷程式類型

開啟舊程式，依下表找出對應的函式（Function）。

| 舊程式的特徵 | 改寫成 |
| --- | --- |
| 有 `def pipe(...)`，沒有設定 `self.type` | [自訂模型（Pipe）](#改寫自訂模型) |
| `self.type = "filter"`，並有 `inlet` 或 `outlet` | [過濾器（Filter）](#改寫過濾器) |
| `self.type = "manifold"`，並有 `self.pipelines` | [提供多個模型的 Pipe](#改寫多模型程式) |

## 改寫自訂模型

| 舊寫法 | 新寫法 |
| --- | --- |
| `class Pipeline` | `class Pipe` |
| `pipe(self, user_message, model_id, messages, body)` | `pipe(self, body)` |
| `user_message` | `body["messages"][-1]["content"]` |
| `messages` | `body["messages"]` |
| `model_id` | `body["model"]` |
| `on_startup`、`on_shutdown` | 沒有對應方法。需要的資料在第一次使用時再準備 |
| `os.getenv` 設定 Valves 預設值 | 在網頁上的設定項目（Valves）填寫 |

舊程式如果使用 `requests` 等待網路，請放進 `asyncio.to_thread`，或改用 `httpx.AsyncClient`，避免其他人的對話一起停住。

## 改寫過濾器

假設舊程式會在提問前加入「請使用繁體中文回答」。

```python
# 舊版 Pipeline
from pydantic import BaseModel


class Pipeline:
    class Valves(BaseModel):
        pipelines: list[str] = ["*"]
        priority: int = 0

    def __init__(self):
        self.type = "filter"
        self.name = "繁體中文提示"
        self.valves = self.Valves()

    async def inlet(self, body: dict, user: dict | None = None) -> dict:
        body["messages"].insert(0, {"role": "system", "content": "請使用繁體中文回答。"})
        return body
```

改寫後的內容如下。

```python
"""
title: 繁體中文提示
author: 教學用
version: 1.0
"""

from pydantic import BaseModel, Field


class Filter:
    class Valves(BaseModel):
        priority: int = Field(default=0, description="數字越小越先執行")

    def __init__(self):
        self.valves = self.Valves()

    async def inlet(self, body: dict, __user__: dict | None = None) -> dict:
        body["messages"].insert(0, {"role": "system", "content": "請使用繁體中文回答。"})
        return body
```

- `self.type` 與 `self.name` 不再需要。
- 使用者參數由 `user` 改成 `__user__`，前後各有兩個底線。
- `Valves` 中的 `pipelines` 不再使用。請在 Open WebUI [指派給模型或設為全域](../Functions/02_安裝啟用與指派.md#依類型指派)。

## 改寫多模型程式

一個程式需要在選單顯示多個模型時，使用 `pipes` 方法。

```python
"""
title: 文字整理
author: 教學用
version: 1.0
"""


class Pipe:
    def pipes(self) -> list[dict]:
        return [
            {"id": "upper", "name": "轉成大寫"},
            {"id": "count", "name": "計算字元"},
        ]

    def pipe(self, body: dict) -> str:
        text = body["messages"][-1]["content"]
        # 模型編號的格式是「函式編號.upper」，只取最後一段
        choice = body["model"].rsplit(".", 1)[-1]
        if choice == "upper":
            return text.upper()
        return f"共 {len(text)} 個字元"
```

**預期結果**：啟用後，模型選單出現兩個選項。選擇計算字元並輸入 `你好`，會得到 `共 2 個字元`。

舊程式的 `self.pipelines` 清單，可以直接移到 `pipes` 方法的 `return`。

## 搬移設定與套件

| 舊環境的內容 | 新的位置 |
| --- | --- |
| `/app/pipelines/*.py` | **管理員控制台 → 函式** |
| `valves.json` 的設定值 | 函式的齒輪圖示 |
| `requirements.txt` 或 Dockerfile 的套件 | 程式開頭的 `requirements: 套件一, 套件二` |
| 存放在容器（Container）內的檔案 | Open WebUI 的 `/app/backend/data` |

函式會與 Open WebUI 共用 Python 套件。安裝不同版本可能影響系統，請只加入需要的套件，並先在測試環境確認。

> 函式能在 Open WebUI 的伺服器執行任何程式。只安裝看得懂或來源可信的內容。

## 讓其他系統使用流程

過去可以直接呼叫 9099。現在 Pipe 會成為 Open WebUI 的模型，其他程式可透過 Open WebUI 的 **應用程式介面（API）** 使用。

1. 在 Open WebUI 的個人設定建立 API 金鑰（Key）。找不到選項時，請管理員開啟這項功能。
2. 將金鑰存入終端機的環境變數。

```bash
export OPENWEBUI_API_KEY="你的金鑰"
```

3. 查詢可用的模型編號。

```bash
curl http://<樹莓派IP>:8080/api/models \
  -H "Authorization: Bearer $OPENWEBUI_API_KEY"
```

4. 呼叫流程，將 `函式編號` 換成查到的 `id`。

```bash
curl http://<樹莓派IP>:8080/api/chat/completions \
  -H "Authorization: Bearer $OPENWEBUI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "函式編號", "stream": false, "messages": [{"role": "user", "content": "樹莓派"}]}'
```

**預期結果**：回答位於 `choices[0].message.content`。

[↑ 回到本章導覽](#05-舊程式對照與常見問題)

## 常見問題

| 問題 | 說明 |
| --- | --- |
| 舊服務還能運作，可以繼續使用嗎？ | 不建議。官方不再修補安全性問題，請儘快搬移 |
| 搬移期間可以同時使用新舊功能嗎？ | 可以。新函式不會影響舊服務，確認結果相同後再停用 |
| 工作需要大量運算，也要放進 Pipe 嗎？ | 不適合。建立獨立服務處理運算，再由 Pipe 呼叫 |
| Pipe 能使用 Ollama 嗎？ | 可以，請參考[第 01 章](./Pipeline_01_第一個Pipeline/README.md)或[串接 Ollama](../Functions/Pipe/串接本機ollama_api.md) |
| 官方範例還能使用嗎？ | 可作為改寫參考，但無法直接貼到函式中 |

<details>
<summary>暫時保留舊服務時的安全設定</summary>

只在搬移期間使用。[單獨執行 Pipeline Server](./Pipeline_01_第一個Pipeline/範例檔/README.md)與[搭配 Open WebUI](./Pipeline_01_第一個Pipeline/範例檔2_open-webui與pipelines/README.md)的舊設定檔，已改成下列做法。

- 必須在 `.env` 設定 `PIPELINES_API_KEY`，不能使用公開的預設金鑰。
- 9099 埠號（Port）只允許 Raspberry Pi 本機連線。
- 不可透過 Cloudflare Tunnel 公開 9099。

更換金鑰後，Open WebUI 中的連線也要同步修改。

</details>

## 自我檢核

- 能判斷舊程式應改寫成 Pipe 或 Filter。
- 已將舊設定值移到設定項目，沒有寫進程式碼。
- 其他系統已改用 Open WebUI 的網址，不再連到 9099。

[⬅️ 04 測試與除錯](./Pipeline_測試與Debug.md) ｜ [🏠 回總覽](./README.md)
