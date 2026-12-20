[課程總覽](../../README.md) › [流程設計總覽](./README.md) › 04 測試與除錯

**學習進度** ｜ [00 認識流程與相容介面](./Pipeline_00_認識Pipeline/README.md) ｜ [01 第一個多步驟流程](./Pipeline_01_第一個Pipeline/README.md) ｜ [02 停用舊服務並保留對外連線](./Pipeline_02_整合Cloudflare/README.md) ｜ [03 改寫維基百科流程](./Pipeline_03_程式碼實作/README.md) ｜ **04 測試與除錯** ｜ [05 舊程式對照與常見問題](./Pipeline_完整教學指南.md)

# 04 測試與除錯

**本章導覽** ｜ [準備測試環境](#準備測試環境) ｜ [直接執行 Pipe](#直接執行-pipe) ｜ [自動檢查結果](#自動檢查結果) ｜ [逐行檢查程式](#逐行檢查程式) ｜ [在 Open WebUI 查看紀錄](#在-open-webui-查看紀錄) ｜ [判斷問題來源](#判斷問題來源) ｜ [自我檢核](#自我檢核)

每次修改都貼到 Open WebUI 再提問，很難分辨是程式錯誤還是設定問題。先在電腦上直接執行 Pipe，確認結果後再安裝，可以更快找到原因。

本章使用[第 03 章的範例檔](./Pipeline_03_程式碼實作/README.md)。

| 檔案 | 用途 |
| --- | --- |
| [`wikipedia_pipe_zh.py`](./Pipeline_03_程式碼實作/範例檔/wikipedia_pipe_zh.py) | 要測試的 Pipe |
| [`run_pipe.py`](./Pipeline_03_程式碼實作/範例檔/run_pipe.py) | 代替 Open WebUI 傳入提問 |
| [`test_wikipedia_pipe.py`](./Pipeline_03_程式碼實作/範例檔/test_wikipedia_pipe.py) | 使用假資料自動檢查結果 |

## 準備測試環境

可在 Raspberry Pi 或自己的電腦操作。尚未安裝 uv 時，先看[安裝步驟](../mcp/自訂MCP_01_第一個自訂工具/uv開發環境.md#安裝-uv)。

1. 從專案根目錄進入範例資料夾。

```bash
cd OpenWebUI/pipeline/Pipeline_03_程式碼實作/範例檔
```

2. 建立虛擬環境（Virtual Environment）。

```bash
uv venv
```

3. 安裝套件。

```bash
uv pip install httpx pydantic pytest
```

4. 啟用虛擬環境。Windows PowerShell 改用 `.venv\Scripts\Activate.ps1`。

```bash
source .venv/bin/activate
```

## 直接執行 Pipe

```bash
python run_pipe.py "樹莓派；Python"
```

**預期結果**：終端機依序顯示 `[狀態] 正在查詢`、`[狀態] 查詢完成`，以及兩個主題的摘要。

`run_pipe.py` 做了兩件事。

- 將文字放進 `body`，格式與 Open WebUI 傳入的資料相同。
- 用 `show_event` 接收狀態訊息，取代畫面上的進度文字。

測試自己的 Pipe 時，把 `from wikipedia_pipe_zh import Pipe` 的檔名換成自己的程式即可。

## 自動檢查結果

網路資料每天都可能改變，不適合用來判斷程式是否正確。測試檔改用固定的假資料，不需要連線。

```bash
python -m pytest -q
```

**預期結果**：顯示 `5 passed`。

| 測試 | 確認的內容 |
| --- | --- |
| `test_summary_is_shortened` | 摘要不超過 300 字 |
| `test_multiple_topics` | 最多查詢三個主題 |
| `test_no_result` | 找不到資料時有清楚說明 |
| `test_connection_error` | 連線失敗時不會停在「正在查詢」 |
| `test_title_request_does_not_search` | 系統產生標題時不會查詢網路 |

### 故意製造錯誤

1. 將 `wikipedia_pipe_zh.py` 的 `SUMMARY_LENGTH` 預設值改成 `200`。
2. 再次執行 `python -m pytest -q`。
3. 找到以 `FAILED` 開頭的文字，確認是 `test_summary_is_shortened`。
4. 將數值改回 `300`，重新測試。

**預期結果**：先看到 `1 failed, 4 passed`，改回後再次顯示 `5 passed`。

## 逐行檢查程式

想查看執行到一半的資料時，可在程式中加入 `breakpoint()`。

1. 在 `pipe` 的 `results = []` 上方加入 `breakpoint()`。
2. 執行 `python run_pipe.py "樹莓派；Python"`。
3. 程式暫停後，輸入 `p topics` 查看分開後的主題。
4. 輸入 `c` 繼續執行。

| 指令 | 用途 |
| --- | --- |
| `p 變數名稱` | 顯示變數內容 |
| `n` | 執行下一行 |
| `s` | 進入函式內部 |
| `c` | 繼續執行到結束或下一個暫停點 |
| `q` | 停止程式 |

> 貼到 Open WebUI 前，**務必刪除 `breakpoint()`**，否則對話會停住。

## 在 Open WebUI 查看紀錄

安裝後仍有問題時，可將資訊寫入容器（Container）的紀錄。

```python
import logging

logger = logging.getLogger(__name__)
logger.warning("查詢 %s 個主題", len(topics))
```

在 Raspberry Pi 查看紀錄。

```bash
docker logs --tail 50 -f open-webui
```

**預期結果**：提問後出現 `查詢 2 個主題`。按 `Ctrl + C` 停止查看，不會關閉 Open WebUI。

> 不要在紀錄中寫入金鑰（Key）、對話全文或客戶資料。檢查完成後，請移除測試用的紀錄。

## 判斷問題來源

| 測試結果 | 優先檢查 |
| --- | --- |
| `pytest` 失敗 | 程式邏輯 |
| `pytest` 成功，`run_pipe.py` 失敗 | 網路連線與外部服務 |
| `run_pipe.py` 成功，Open WebUI 失敗 | 函式是否啟用、設定項目與套件 |
| 本機能連到 Ollama，Open WebUI 不行 | 橋接網路（Bridge Network）內的 `127.0.0.1` 是容器自己，改用 `host.docker.internal` |

## 自我檢核

- 能用 `run_pipe.py` 查詢自己指定的主題。
- 測試顯示 `5 passed`。
- 能從失敗訊息找到需要修改的設定。

[⬅️ 03 改寫維基百科流程](./Pipeline_03_程式碼實作/README.md) ｜ [🏠 回總覽](./README.md) ｜ [05 舊程式對照與常見問題 ➔](./Pipeline_完整教學指南.md)
