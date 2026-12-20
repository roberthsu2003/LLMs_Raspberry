[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 01 第一個自訂工具](./README.md) › uv 開發環境

# uv 開發環境：第一個自訂工具

不同範例需要不同版本的套件，全部裝在系統裡容易互相衝突。**虛擬環境（Virtual Environment）** 為每個專案準備獨立的套件空間，**uv** 則能快速建立環境與安裝套件。

> PiOS 不允許直接用 `pip` 安裝到系統，會顯示 `externally-managed-environment`。使用虛擬環境就能避免這個問題。

## 安裝 uv

1. 依作業系統執行安裝指令。

| 作業系統 | 指令 |
| --- | --- |
| PiOS、Linux、macOS | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Windows（PowerShell） | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` |

2. 關閉並重新開啟終端機。
3. 確認安裝成功。

```bash
uv --version
```

**預期結果**：顯示 uv 的版本號碼。

## 建立環境

1. 從專案根目錄進入程式資料夾。

```bash
cd OpenWebUI/mcp/自訂MCP_01_第一個自訂工具/範例檔/mcpo-custom
```

2. 建立虛擬環境，會產生 `.venv` 資料夾。

```bash
uv venv
```

3. 安裝範例需要的套件。

```bash
uv pip install -r requirements.txt
```

4. 啟用虛擬環境。

| 作業系統 | 指令 |
| --- | --- |
| PiOS、Linux、macOS | `source .venv/bin/activate` |
| Windows（PowerShell） | `.venv\Scripts\Activate.ps1` |
| Windows（命令提示字元） | `.venv\Scripts\activate.bat` |

5. 確認範例可以執行。

```bash
python test_tools.py
```

**預期結果**：第一行顯示 `8`，終端機的提示文字前方出現目前環境的名稱。

## 常用指令

| 想做的事 | 指令 |
| --- | --- |
| 安裝其他套件 | `uv pip install 套件名稱` |
| 查看已安裝的套件 | `uv pip list` |
| 離開虛擬環境 | `deactivate` |

安裝新套件後，記得把名稱加入 `requirements.txt`，否則 Docker 容器（Container）內不會有這個套件。

## 虛擬環境與 Docker 的分工

- **虛擬環境** 用於開發與測試，修改程式後能立即執行。
- **Docker** 用於長期執行，讓 Open WebUI 隨時可以呼叫工具。

兩者各自安裝套件，不會互相影響。`.venv` 可隨時刪除重建，也已設定不納入版本控制。

<details>
<summary>不安裝 uv，改用 Python 內建的 venv</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

</details>

[⬅️ 回到第一個自訂工具](./README.md)
