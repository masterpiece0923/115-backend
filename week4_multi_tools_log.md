# Week 4：成功與失敗 log

- 程式：`week4_multi_tools.py`
- 執行日期：2026-12-13
- 執行環境：Groq 的 OpenAI 相容 API，model `openai/gpt-oss-120b`（由 `.env` 的 `API_URL`、`MODEL` 設定）

## 失敗組

- 指令：`python week4_multi_tools.py fail`
- 任務：`先讀 notes.txt；讀不到就抓 https://example.com，並用兩三句話說明兩次結果的差別。`

| step | 工具 | 結果 | messages |
|---|---|---|---|
| 1 | `read_file` | `ok False`，`error.type` 是 `file_not_found` | 1 -> 3 |
| 2 | `http_get` | `ok True`，`status_code` 200 | 3 -> 5 |
| 3 | 無（final） | 回覆提到讀不到 `notes.txt` | 5 |

```text
status: 200
step 1 tool_call  read_file  ok False  messages 1 -> 3
  tool result: {"ok": false, "tool": "read_file", "error": {"type": "file_not_found", "message": "no file at notes.txt", "path": "notes.txt"}}
status: 200
step 2 tool_call  http_get  ok True  messages 3 -> 5
  tool result: {"ok": true, "tool": "http_get", "result": {"status_code": 200, "body_summary": "<!doctype html><html lang=en><head><meta charset=utf-8><link rel=icon href=data:,><meta name=viewport content=\"width=dev"}}
status: 200
step 3 final  messages 5  stop: no tool_calls
reply: **結果差別說明：**

1. **讀取 notes.txt**：嘗試從本機讀取 `notes.txt` 時，系統回報「檔案不存在」的錯誤，表示本地沒有這個檔案或路徑不對。  
2. **抓取 https://example.com**：改用 HTTP GET 成功取得回應，狀態碼 200，回傳的內容是一段 HTML 起始標籤（`<!doctype html><html lang=en>…`），說明這是一個網頁的原始碼。  

簡而言之，第一次是本機檔案缺失，第二次則成功取得遠端網站的 HTML。
```

## 成功組

- 指令：`python week4_multi_tools.py success`
- 任務：`先用 read_file 讀 week1_single_call.py，再用 http_get 抓 https://example.com，各用一句話說明內容。`

| step | 工具 | 結果 | messages |
|---|---|---|---|
| 1 | `read_file` | `ok True` | 1 -> 3 |
| 2 | `http_get` | `ok True`，`status_code` 200 | 3 -> 5 |
| 3 | 無（final） | 分別說明兩個結果 | 5 |

```text
status: 200
step 1 tool_call  read_file  ok True  messages 1 -> 3
  tool result: {"ok": true, "tool": "read_file", "result": {"path": "week1_single_call.py", "text": "import json\nimport os\n\nimport requests\n\nAPI_URL = \"https://integrate.api.nvidia.com/v1/chat/completions\"\nMODEL = \"minimaxai/minimax-m3.1-flash\"\n\n\ndef call_model(messages):\n    api_key = os.environ[\"NV"}}
status: 200
step 2 tool_call  http_get  ok True  messages 3 -> 5
  tool result: {"ok": true, "tool": "http_get", "result": {"status_code": 200, "body_summary": "<!doctype html><html lang=en><head><meta charset=utf-8><link rel=icon href=data:,><meta name=viewport content=\"width=dev"}}
status: 200
step 3 final  messages 5  stop: no tool_calls
reply: - `week1_single_call.py` 讀取到的程式碼開頭是：匯入 `json、os、requests`，設定 API URL 與模型名稱，並定義 `call_model(messages)` 以從環境變數取得金鑰呼叫 NVIDIA API。  
- `https://example.com` 回傳的 HTTP 狀態碼為 **200**，內容是一個簡單的 HTML 頁面，包含 `<!doctype html><html lang=en>…` 的基本結構。
```
