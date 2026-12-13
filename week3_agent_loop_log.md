# Week 3：多步執行 log

- 程式：`week3_agent_loop.py`
- 執行日期：2026-12-13
- 執行環境：Groq 的 OpenAI 相容 API，model `openai/gpt-oss-120b`（由 `.env` 的 `API_URL`、`MODEL` 設定）
- 任務：`用 http_get 依序抓取 https://example.com 和 https://example.org，各用一句話說明內容。`

## messages 數量變化

| step | 類型 | messages | 這一輪增加了什麼 |
|---|---|---|---|
| 1 | tool_call | 1 -> 3 | 一則 assistant（含 `tool_calls`）、一則 tool |
| 2 | tool_call | 3 -> 5 | 一則 assistant（含 `tool_calls`）、一則 tool |
| 3 | final | 5 | 沒有增加；回應沒有 `tool_calls`，迴圈停止 |

## 完整執行輸出

```text
status: 200
step 1 tool_call  http_get  messages 1 -> 3
status: 200
step 2 tool_call  http_get  messages 3 -> 5
status: 200
step 3 final  messages 5  stop: no tool_calls
reply: - **https://example.com** – 這是一個示範性網站，展示了基本的 HTML 結構與範例文字，常用於測試與說明。  
- **https://example.org** – 這也是一個示範性網站，提供與 example.com 類似的簡易 HTML 範例，同樣用於測試與說明目的。
```
