[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [過濾器](../04_過濾器Filter.md) › 測試與除錯

# 過濾器的測試與除錯

直接在 Open WebUI 修改 **過濾器（Filter）**，每次都要儲存、提問再看結果。先在自己的電腦用測試資料執行，能更快找到錯誤。

**本章導覽** ｜ [建立環境](#建立環境) ｜ [直接測試](#直接測試) ｜ [自動測試](#自動測試) ｜ [查看執行過程](#查看執行過程) ｜ [安裝額外套件](#安裝額外套件) ｜ [常見問題](#常見問題)

## 建立環境

**虛擬環境（Virtual Environment）** 能把這次練習的套件與電腦上的其他專案分開。以下使用 `uv` 管理。

1. 安裝 `uv`。

   macOS 或 Linux：

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   Windows PowerShell：

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. 查詢 Open WebUI 使用的 Python 版本。

   ```bash
   docker exec open-webui python --version
   ```

3. 建立練習資料夾與虛擬環境。把 `3.12` 換成上一步看到的版本。

   ```bash
   mkdir filter-lab
   cd filter-lab
   uv venv --python 3.12
   ```

4. 啟動虛擬環境。

   ```bash
   source .venv/bin/activate      # macOS 或 Linux
   # .venv\Scripts\activate       # Windows
   ```

5. 安裝測試需要的套件。

   ```bash
   uv pip install pydantic pytest
   ```

[↑ 回到本章導覽](#過濾器的測試與除錯)

## 直接測試

1. 將[「天天開心」範例](./在回答結尾加天天開心.md)的程式碼存成 `my_filter.py`。
2. 在同一個資料夾建立 `try_filter.py`。

   ```python
   from my_filter import Filter

   my_filter = Filter()

   question = {"messages": [{"role": "user", "content": "請介紹台灣"}]}
   result = my_filter.inlet(question)
   print("提問：", result["messages"][-1]["content"])

   answer = {
       "messages": [
           {"role": "user", "content": "你好"},
           {"role": "assistant", "content": "你好，需要什麼協助？"},
       ]
   }
   result = my_filter.outlet(answer)
   print("回答：", result["messages"][-1]["content"])
   ```

3. 執行測試。

   ```bash
   python try_filter.py
   ```

**預期結果**：提問維持原文，回答的結尾多了「天天開心」。

> 若方法以 `async def` 開頭，請先 `import asyncio`，再寫成 `asyncio.run(my_filter.inlet(question))`。

## 自動測試

把檢查條件寫成測試，之後修改程式時，一個指令就能確認舊功能仍然正常。

1. 建立 `test_my_filter.py`。

   ```python
   from my_filter import Filter


   def test_inlet_keeps_question():
       body = {"messages": [{"role": "user", "content": "測試"}]}
       result = Filter().inlet(body)
       assert result["messages"][-1]["content"] == "測試"


   def test_outlet_adds_text():
       body = {"messages": [{"role": "assistant", "content": "你好"}]}
       result = Filter().outlet(body)
       assert result["messages"][-1]["content"].endswith("天天開心")
   ```

2. 執行測試。

   ```bash
   python -m pytest -v
   ```

**預期結果**：畫面顯示 `2 passed`。

[↑ 回到本章導覽](#過濾器的測試與除錯)

## 查看執行過程

匯入 Open WebUI 後，可用 `print()` 把資料寫進日誌。

```python
def inlet(self, body: dict) -> dict:
    print(f"[我的過濾器] 收到：{body['messages'][-1]['content']}")
    return body
```

送出訊息後，在 Raspberry Pi 執行：

```bash
docker logs --tail 50 open-webui
```

> 日誌會留下對話內容。測試完成後請移除 `print()`，也不要印出金鑰。

<details>
<summary>在自己的電腦逐行執行</summary>

在要暫停的位置加上 `breakpoint()`，再執行 `python try_filter.py`。

| 輸入 | 作用 |
| --- | --- |
| `n` | 執行下一行 |
| `s` | 進入被呼叫的函式 |
| `p 變數名稱` | 顯示變數內容 |
| `c` | 繼續執行 |
| `q` | 離開 |

匯入 Open WebUI 前務必移除 `breakpoint()`，否則對話會停住。

使用 VS Code 時，也可以在 `try_filter.py` 點選行號左側設定中斷點，再按 `F5`。

</details>

<details>
<summary>用 logging 區分訊息的重要程度</summary>

```python
import logging

logger = logging.getLogger(__name__)


class Filter:
    def inlet(self, body: dict) -> dict:
        logger.info("訊息數量：%s", len(body.get("messages", [])))
        return body
```

長期使用的過濾器適合採用 `logging`，可依重要程度決定要顯示哪些訊息。

</details>

## 安裝額外套件

| 使用位置 | 方法 |
| --- | --- |
| 自己的電腦 | `uv pip install 套件名稱` |
| Open WebUI | 在程式開頭的 `requirements` 列出套件，以逗號分隔 |
| 固定部署 | 在自訂 Dockerfile 預先安裝 |

```python
"""
title: 我的過濾器
requirements: requests, pydantic
"""
```

儲存函式時，Open WebUI 會嘗試安裝這些套件。重建容器後需要重新安裝，因此主機必須能連上網路。

<details>
<summary>用 Dockerfile 預先安裝套件</summary>

```dockerfile
FROM ghcr.io/open-webui/open-webui:main

RUN pip install --no-cache-dir langdetect
```

適合無法連網，或同時執行多個 Open WebUI 實例的環境。

</details>

## 常見問題

### 出現 `ModuleNotFoundError`

確認 `requirements` 已列出套件，並檢查日誌中的安裝訊息。伺服器可能無法連網，或管理員停用了自動安裝。

### `outlet` 沒有執行

先確認過濾器已啟用並指派。若是由其他程式直接呼叫 Open WebUI 的 **應用程式介面（API）**，是否執行 `outlet` 會因版本而異，請以網頁聊天的結果為準。

### 如何確認設定項目已生效

在 `inlet` 暫時加入下列程式，修改設定後再送出訊息並查看日誌。設定含有金鑰時請勿使用。

```python
print(self.valves.model_dump())
```

## 參考資料

- [官方文件 Filter Function](https://docs.openwebui.com/features/extensibility/plugin/functions/filter/)
- [自訂模型（Pipe）的測試與除錯](../../pipeline/Pipeline_測試與Debug.md)

[⬅️ 提問翻成英文](./繁中轉換為英文.md) ｜ [🏠 回總覽](../README.md)
