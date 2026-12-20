[課程總覽](../../../README.md) › [Open WebUI 總覽](../../README.md) › [測試文件](../README.md) › 產品說明書測試

# 產品說明書測試

使用三份簡短的英文說明書，測試中文問題能否找到正確產品與數字。

## 測試前準備

1. 把 [manual_brewbot_x1.txt](./manual_brewbot_x1.txt)、[manual_soniccloud_9.txt](./manual_soniccloud_9.txt) 與 [manual_floragard_pro.txt](./manual_floragard_pro.txt) 加入同一個知識庫。
2. 依照 [RAG 教學](../../檢索增強生成_RAG.md#建立專用模型)建立 `產品客服` 模型。
3. 每題使用新對話，並以 `#` 附加知識庫。
4. 先核對來源，再核對答案。

## 測試題

| 題號 | 類型 | 問題 | 正確答案 |
| --- | --- | --- | --- |
| 1 | 規格 | SonicCloud 9 開啟與關閉主動降噪時，電池分別可用多久？ | 開啟 30 小時，關閉 45 小時 |
| 2 | 規格 | BrewBot X1 的水箱容量是多少？支援 5GHz WiFi 嗎？ | 1.5 公升；不支援，只能使用 2.4GHz |
| 3 | 規格 | SonicCloud 9 充滿電需要多久？ | 2 小時 |
| 4 | 操作 | 如何將 BrewBot X1 恢復出廠設定？ | 同時按住電源鍵與 Brew 鍵 10 秒 |
| 5 | 操作 | SonicCloud 9 如何切換到通透模式？ | 長按右耳罩觸控板 2 秒 |
| 6 | 操作 | FloraGard Pro 的探針要插入多深？ | 約 3 到 4 英吋 |
| 7 | 燈號 | BrewBot X1 的 Clean 燈變成橘色，代表什麼？ | 已完成 300 次沖煮，需要除垢 |
| 8 | 故障 | BrewBot X1 顯示 E02，該怎麼辦？ | 研磨機卡住，清理咖啡豆槽 |
| 9 | 故障 | BrewBot X1 顯示 E03，該怎麼辦？ | 過熱保護，拔除電源等待 30 分鐘 |
| 10 | 限制 | FloraGard Pro 可以放在戶外淋雨嗎？ | 可在戶外使用，但不可淋大雨，並非完全防水 |
| 11 | 比較 | SonicCloud 9 與 FloraGard Pro 閃爍紅燈，各代表什麼？ | 耳機電量低於 10%；植物監測器表示土壤嚴重缺水 |
| 12 | 未提及 | BrewBot X1 的保固期限是多久？ | 文件中未提及 |

## 觀察重點

- 第 1 題檢查是否對調兩個數字。
- 第 11 題需要兩份文件。只答對一項時，提高 Top K 再試一次。
- 第 12 題檢查模型是否把耳機的一年保固，誤用到咖啡機。

### 比較中文與英文問題

使用預設嵌入模型，分別輸入以下兩題：

```text
植物監測器的探針要插入土壤多深？
```

```text
How deep should the plant monitor probe be inserted into the soil?
```

**預期結果**：英文問題較容易找到正確來源。改用[跨語言的嵌入模型](../../跨語言的embedding模型.md)並重新索引後，兩題都應該找到。

---

[🏠 回測試文件總覽](../README.md)
