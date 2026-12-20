[課程總覽](../../../../README.md) › [MCP 總覽](../../README.md) › [用 Docker Compose 管理 mcpo](../../使用docker_compose整合Dockerfile.md) › 實作範例

# 實作範例：用 Docker Compose 管理 mcpo

本資料夾提供可直接啟動的設定檔。準備步驟、設定說明與常見問題，請看[完整教學](../../使用docker_compose整合Dockerfile.md)。

1. 依照教學建立 `webui-net` 網路，並停止名稱相同的容器（Container）。
2. 在本資料夾執行下列指令。

```bash
docker compose up -d --build
```

3. 在瀏覽器開啟 `http://<樹莓派IP>:8000/docs`。

**預期結果**：頁面可以正常開啟。

[⬅️ 回到完整教學](../../使用docker_compose整合Dockerfile.md)
