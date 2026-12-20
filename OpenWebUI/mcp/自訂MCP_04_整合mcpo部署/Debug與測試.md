[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 04 部署與維護](./README.md) › 除錯與測試

# 除錯與測試：部署與維護

部署後找不到問題時，依照「容器、工具、Open WebUI」的順序檢查。程式本身的測試方式，請看[第一個自訂工具的除錯教學](../自訂MCP_01_第一個自訂工具/Debug與測試.md)。

以下指令都在 `範例檔` 資料夾執行。

## 檢查容器

1. 查看容器（Container）狀態。

```bash
docker compose ps
```

2. 查看執行紀錄。

```bash
docker compose logs --tail 50 mcpo-custom
```

**預期結果**：狀態為 `Up`，紀錄包含 `Uvicorn running on http://0.0.0.0:8000`。

## 檢查工具

在容器內執行測試程式。

```bash
docker compose exec mcpo-custom python test_tools.py
```

**預期結果**：顯示 `8` 與 `Hello 小明, 這是自訂 MCP Server`。

接著從 Raspberry Pi 呼叫工具。

```bash
curl -X POST http://127.0.0.1:8003/add \
  -H "Content-Type: application/json" \
  -d '{"a": 3, "b": 5}'
```

**預期結果**：顯示 `8`。已設定金鑰（Key）時會得到 `401`，請在指令中加入 `-H "Authorization: Bearer 你的金鑰"`。

## 檢查 Open WebUI 能否連線

使用橋接網路（Bridge Network）時，從 Open WebUI 的容器內讀取工具說明。

```bash
docker exec open-webui curl -s http://mcpo-custom:8000/openapi.json
```

**預期結果**：顯示一段包含 `/add` 的 JSON。

| 結果 | 處理方式 |
| --- | --- |
| 沒有任何內容 | 執行 `docker network inspect webui-net`，確認兩個容器都在清單內 |
| 能取得 JSON，但對話中不能使用 | 檢查 Open WebUI 的連線類型、驗證設定與工具開關 |

[⬅️ 回到部署與維護](./README.md)
