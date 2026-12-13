import json
import os
from pathlib import Path

import requests

API_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL = "minimaxai/minimax-m3.1-flash"
MAX_STEPS = 5

HTTP_GET_TOOL = {
    "type": "function",
    "function": {
        "name": "http_get",
        "description": "Fetch a URL with HTTP GET. Return status code and a short body summary.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Absolute http(s) URL to fetch.",
                }
            },
            "required": ["url"],
        },
    },
}


def load_dotenv(path=".env"):
    env_file = Path(__file__).with_name(path)
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def call_model(messages):
    api_key = os.environ["NVIDIA_API_KEY"]
    resp = requests.post(
        os.environ.get("API_URL", API_URL),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": os.environ.get("MODEL", MODEL),
            "messages": messages,
            "tools": [HTTP_GET_TOOL],
            "max_tokens": 512,
            "temperature": 1,
            "top_p": 0.95,
        },
        timeout=60,
    )
    print("status:", resp.status_code)
    data = resp.json()
    if not resp.ok:
        print("error:", data.get("error", data))
        raise SystemExit(1)
    return data["choices"][0]["message"]


def http_get(url):
    resp = requests.get(url, timeout=10)
    return {
        "status_code": resp.status_code,
        "body_summary": resp.text[:120],
    }


def dispatch(name, arguments):
    if name != "http_get":
        raise ValueError(f"unknown tool: {name}")
    args = json.loads(arguments)
    return http_get(args["url"])


def run(task):
    messages = [{"role": "user", "content": task}]

    for step in range(1, MAX_STEPS + 1):
        before = len(messages)
        message = call_model(messages)
        calls = message.get("tool_calls") or []

        # 停止條件看 tool_calls，不看 content：兩者可能同時有值
        if not calls:
            print(f"step {step} final  messages {before}  stop: no tool_calls")
            print("reply:", message.get("content"))
            return message.get("content")

        # 先放原樣的 assistant，再放對應的 tool，下一輪 id 才對得上
        messages.append(message)
        for call in calls:
            result = dispatch(call["function"]["name"], call["function"]["arguments"])
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

        names = ", ".join(call["function"]["name"] for call in calls)
        print(f"step {step} tool_call  {names}  messages {before} -> {len(messages)}")

    print(f"max_steps {MAX_STEPS} reached  messages {len(messages)}")
    return None


if __name__ == "__main__":
    load_dotenv()
    run("用 http_get 依序抓取 https://example.com 和 https://example.org，各用一句話說明內容。")
