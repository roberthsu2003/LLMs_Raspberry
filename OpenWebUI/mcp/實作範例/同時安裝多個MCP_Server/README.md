[課程總覽](../../../../README.md) › [MCP 總覽](../../README.md) › [同時使用多個工具](../../同時安裝多個MCP_Server.md) › 實作範例

# 實作範例：同時使用多個工具

本資料夾提供可直接啟動的設定檔。準備步驟、設定說明與常見問題，請看[完整教學](../../同時安裝多個MCP_Server.md)。

1. 依照教學建立 `webui-net` 網路，並停止名稱相同的容器（Container）。
2. 在本資料夾執行下列指令。

```bash
docker compose up -d --build open-webui mcpo
```

3. 在瀏覽器開啟 `http://<樹莓派IP>:8000/time/docs`。

**預期結果**：頁面可以正常開啟。

[⬅️ 回到完整教學](../../同時安裝多個MCP_Server.md)
