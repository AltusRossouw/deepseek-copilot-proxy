"""Strip reasoning_content from DeepSeek responses so GitHub Copilot multi-turn works."""
import json
import os
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
import httpx

URL = "https://api.deepseek.com/v1/chat/completions"
KEY = os.environ["DEEPSEEK_API_KEY"]

app = FastAPI()
client = httpx.AsyncClient(timeout=httpx.Timeout(120.0))


@app.post("/chat/completions")
async def chat(request: Request):
    body = await request.json()
    for msg in body.get("messages", []):
        msg.pop("reasoning_content", None)
    body["model"] = "deepseek-v4-pro"
    body["thinking"] = {"type": "disabled"}

    r = await client.post(URL, headers={"Authorization": f"Bearer {KEY}"}, json=body)

    if body.get("stream", False):
        async def strip():
            buffer = b""
            async for chunk in r.aiter_bytes():
                buffer += chunk
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    line = line + b"\n"
                    if line.startswith(b"data: ") and line != b"data: [DONE]\n":
                        try:
                            data = json.loads(line[6:])
                            for c in data.get("choices", []):
                                c.get("delta", {}).pop("reasoning_content", None)
                            line = b"data: " + json.dumps(data).encode() + b"\n"
                        except json.JSONDecodeError:
                            pass
                    yield line
            if buffer:
                yield buffer
        return StreamingResponse(strip(), media_type="text/event-stream")

    data = r.json()
    for choice in data.get("choices", []):
        choice.get("message", {}).pop("reasoning_content", None)
    return data
