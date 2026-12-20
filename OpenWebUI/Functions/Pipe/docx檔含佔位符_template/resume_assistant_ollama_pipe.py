"""
title: 履歷表單填寫助手 (Ollama 版)
author: 教學用
version: 2.0
description: 使用 Ollama 收集使用者輸入，填入 template_form.docx 並由瀏覽器下載
requirements: docxtpl, requests
"""

import asyncio
import os
import io
import json
import re
import base64
import requests
from docxtpl import DocxTemplate
from pydantic import BaseModel, Field


TEMPLATE_PATH = "/app/backend/data/uploads/template_form.docx"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

FIELDS = [
    "name", "id_number", "phone", "email", "gender", "marital_status",
    "school_1", "graduation_year_1",
    "school_2", "graduation_year_2",
    "school_3", "graduation_year_3",
    "school_4", "graduation_year_4",
    "programming_languages", "other_languages", "skills",
    "company_1", "position_1", "years_1", "duties_1",
    "company_2", "position_2", "years_2", "duties_2",
    "company_3", "position_3", "years_3", "duties_3",
    # 以下名稱必須與 Word 範本的佔位符完全相同
    "溝通力_excellent", "溝通力_good", "溝通力_fair",
    "團隊協作_excellent", "團隊協作_good", "團隊協作_fair",
    "問題解決_excellent", "問題解決_good", "問題解決_fair",
    "領導力_excellent", "領導力_good", "領導力_fair",
    "學習力_excellent", "學習力_good", "學習力_fair",
    "special_needs", "remarks",
    "confirm_accuracy", "consent_recruitment", "consent_notification", "consent_privacy",
    "signer_name", "signature_date", "signature", "signature_notes",
]

SYSTEM_PROMPT = """你是一個履歷表單填寫助手。
你的任務是透過對話收集使用者的個人資料，然後將資料填入履歷表單。

表單欄位說明：
- name: 姓名
- id_number: 身分證字號
- phone: 電話
- email: 電子郵件
- gender: 性別
- marital_status: 婚姻狀況
- school_1、school_2、school_3、school_4: 依序為高中、大學、碩士、博士的學校名稱
- graduation_year_1~4: 對應學校的畢業年份
- programming_languages: 程式語言技能
- other_languages: 其他語言能力
- skills: 其他技能
- company_1~3: 公司名稱（最多3間）
- position_1~3: 職位
- years_1~3: 任職年資
- duties_1~3: 工作職責
- 溝通力、團隊協作、問題解決、領導力、學習力：欄位名稱各加上 _excellent（優秀）、_good（良好）或 _fair（普通），例如 溝通力_excellent，符合的欄位填 ✓，其餘留空
- special_needs: 特殊需求
- remarks: 備註
- confirm_accuracy/consent_recruitment/consent_notification/consent_privacy: 同意聲明（填 ✓ 或空白）
- signer_name: 簽名人姓名
- signature_date: 簽名日期
- signature: 簽名
- signature_notes: 簽名備註

請用繁體中文與使用者對話，逐步收集資料。
當你認為已收集足夠資料可以產生表單時，請輸出一個 JSON 區塊，格式如下：
```json
{"action": "generate_form", "data": { ...所有欄位的值... }}
```
未填寫的欄位請填入空字串 ""。
【非常重要】：當你最後準備輸出 JSON 時，請「直接」輸出 JSON 區塊，不要在前綴加上多餘的提醒對話！
"""


def build_download_js(data, filename, mime_type):
    """產生讓瀏覽器下載檔案的 JavaScript"""
    encoded = base64.b64encode(data).decode("ascii")
    return f"""
        const bytes = Uint8Array.from(atob({json.dumps(encoded)}), c => c.charCodeAt(0));
        const url = URL.createObjectURL(new Blob([bytes], {{ type: {json.dumps(mime_type)} }}));
        const link = document.createElement("a");
        link.href = url;
        link.download = {json.dumps(filename)};
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 10000);
        return true;
    """


class Pipe:
    class Valves(BaseModel):
        OLLAMA_API_URL: str = Field(default="http://127.0.0.1:11434/v1/chat/completions", description="Ollama API 端點 (相容 OpenAI 格式)")
        OLLAMA_MODEL: str = Field(default="gpt-oss:20b-cloud", description="模型名稱，需與 ollama list 相同。處理真實個資時請勿使用 -cloud 模型")

    def __init__(self):
        self.valves = self.Valves()

    def _api_url(self):
        return self.valves.OLLAMA_API_URL or os.environ.get("OLLAMA_API_URL", "http://127.0.0.1:11434/v1/chat/completions")

    def _model_name(self):
        return self.valves.OLLAMA_MODEL or os.environ.get("OLLAMA_MODEL", "gemma4:31b-cloud")

    def _generate_docx(self, data):
        """把資料填入範本，傳回檔案內容與檔名"""
        context = {field: data.get(field, "") for field in FIELDS}
        doc = DocxTemplate(TEMPLATE_PATH)
        doc.render(context)
        buf = io.BytesIO()
        doc.save(buf)
        # 檔名不可含有斜線等符號
        name = re.sub(r'[\\/:*?"<>|\s]+', "_", str(data.get("name") or "output"))
        return buf.getvalue(), f"履歷表_{name}.docx"

    async def _download(self, data, event_call):
        """製作檔案並請瀏覽器下載，傳回要顯示的訊息"""
        content, filename = self._generate_docx(data)
        if not event_call:
            return "\n\n⚠️ 表單已產生，但目前的環境無法下載，請改用網頁聊天畫面。"
        result = await event_call(
            {
                "type": "execute",
                "data": {"code": build_download_js(content, filename, DOCX_MIME)},
            }
        )
        if result is not True:
            return "\n\n⚠️ 瀏覽器沒有完成下載，請保持聊天畫面開啟後再試一次。"
        return f"\n\n✅ 表單已產生，瀏覽器會下載 {filename}。請逐項核對內容。"

    def _extract_action(self, text):
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except Exception:
                pass

        # 嘗試尋找無 markdown tag、直接裸露的 JSON
        match = re.search(r"(\{.*\})", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except Exception:
                pass

        return None

    async def pipe(self, body, __user__=None, __event_emitter__=None, __event_call__=None):
        api_url = self._api_url()
        if not api_url:
            return "❌ 請設定 OLLAMA_API_URL"

        messages = body.get("messages", [])
        if not messages:
            return "❌ 沒有收到訊息"

        try:
            # 建立發送給 Ollama 的訊息格式
            payload_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for msg in messages:
                payload_messages.append({"role": msg["role"], "content": msg["content"]})

            payload = {
                "model": self._model_name(),
                "messages": payload_messages,
                "stream": False,
                # 許多在地端模型為了確保不亂說話，可以調低 temperature
                "temperature": 0.2
            }

            headers = {
                "Content-Type": "application/json"
            }

            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": "正在等待 Ollama 回應，模型較大時需要久一點...", "done": False}
                })

            # 放到另一個執行緒等待，避免其他人的對話一起停住
            response = await asyncio.to_thread(
                requests.post, api_url, json=payload, headers=headers, timeout=300
            )
            response.raise_for_status()

            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": "回應完成", "done": True}
                })

            # 解析 OpenAI 相容格式的回應
            result = response.json()
            reply_text = result["choices"][0]["message"]["content"]

            # 檢查是否產生表單
            action = self._extract_action(reply_text)
            if action and action.get("action") == "generate_form":
                form_data = action.get("data", {})

                clean = re.sub(r"```(?:json)?.*?```", "", reply_text, flags=re.DOTALL).strip()
                if clean == reply_text or clean.startswith("{"):
                    clean = re.sub(r"\{.*\}", "", reply_text, flags=re.DOTALL).strip()

                try:
                    return clean + await self._download(form_data, __event_call__)
                except Exception as docx_err:
                    err_msg = (
                        f"\n\n---\n❌ **產生 Word 檔案失敗**\n\n"
                        f"**錯誤原因**：讀取或渲染範本檔 `{TEMPLATE_PATH}` 時失敗。\n\n"
                        f"**詳細訊息**：`{str(docx_err)}`\n\n"
                        f"> 💡 **開發提示**：系統可能遇到了 `TemplateSyntaxError: Expected an expression` 錯誤，這通常代表被掛載的 `.docx` 範本中包含了「空白的」或「語法錯誤的」 Jinja2 標籤（例如不小心打出了 `{{{{ }}}}` 但中間沒內容）。請用 Word 開啟您的上傳檔案，仔細檢查是否有殘留的大括號標記！"
                    )
                    return clean + err_msg

            return reply_text

        except requests.exceptions.ConnectionError:
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": "連線失敗", "done": True}
                })
            return f"❌ 無法連線至 Ollama 主機：{api_url}。請確認 Ollama 正在運行且開啟 OLLAMA_HOST=0.0.0.0。"
        except Exception as e:
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": "執行失敗", "done": True}
                })
            return "❌ 發生錯誤：{}".format(str(e))
