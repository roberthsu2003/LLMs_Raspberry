[課程總覽](../../../../README.md) › [流程設計總覽](../../README.md) › [02 停用舊服務並保留對外連線](../../Pipeline_02_整合Cloudflare/README.md) › 實作範例

# 實作範例：Open WebUI 與 Cloudflare Tunnel

[`docker-compose.yml`](./docker-compose.yml) 會啟動 Open WebUI 與 Cloudflare Tunnel。舊版的 Pipeline Server 已移除，流程改用 Open WebUI 的自訂模型（Pipe）執行。

1. 依照[第 02 章](../../Pipeline_02_整合Cloudflare/README.md#保留對外連線)確認網路與資料 Volume。
2. 執行 `cp .env.example .env`，填入 Cloudflare 權杖（Token）。
3. 在本資料夾執行 `docker compose up -d`。
4. 開啟 `http://<樹莓派IP>:8080`。

**預期結果**：能登入 Open WebUI，並看到原有對話。

[⬅️ 回到第 02 章](../../Pipeline_02_整合Cloudflare/README.md)
