[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 02 呼叫外部 API](./README.md) › 除錯與測試

# 除錯與測試：呼叫外部 API

天氣工具會受到網路與外部服務影響。請先確認程式能取得資料，再檢查 Open WebUI 的連線。四種測試方式的完整說明，請看[第一個自訂工具的除錯教學](../自訂MCP_01_第一個自訂工具/Debug與測試.md)。

以下指令都在 `範例檔/mcpo-custom` 執行，並已依照 [uv 開發環境](./uv開發環境.md)啟用環境。

## 直接查詢天氣

```bash
python test_tools.py
```

**預期結果**：顯示台北與高雄的氣溫與天氣代碼。這項測試需要網路連線。

## 用網頁測試

1. 啟動 mcpo。

```bash
mcpo --port 8000 -- python server.py
```

2. 開啟 `http://localhost:8000/docs`，展開 `/get_weather`。
3. 點選 `Try it out`，將 `city` 改成 `高雄`。
4. 點選 `Execute`。

**預期結果**：`Response body` 顯示高雄的氣溫。

## 用 MCP 用戶端測試

1. 複製上一章的測試程式。

```bash
cp ../../../自訂MCP_01_第一個自訂工具/範例檔/mcpo-custom/test_client.py .
```

2. 將最後的測試改成下列內容。

```python
result = await session.call_tool("get_weather", arguments={"city": "台北"})
print("get_weather 結果:", result.content[0].text)
```

3. 執行 `python test_client.py`，確認透過 **模型上下文協定（MCP）** 也能取得天氣。

## 判斷問題來源

| 測試結果 | 可能原因 |
| --- | --- |
| 直接查詢失敗 | 網路中斷，或 Open-Meteo 暫時無法使用 |
| 直接查詢成功，網頁測試失敗 | 套件版本或 mcpo 的啟動指令有誤 |
| 網頁測試成功，對話中失敗 | 檢查 Open WebUI 的連線類型、網址與工具開關 |

[⬅️ 回到呼叫外部 API](./README.md)
