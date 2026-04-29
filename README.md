# DeepSeek Copilot Proxy

Tiny proxy that makes [DeepSeek V4 Pro](https://api-docs.deepseek.com/) work with [GitHub Copilot Chat](https://code.visualstudio.com/) in VS Code.

## The Problem

DeepSeek V4 Pro returns `reasoning_content` in its responses. Copilot doesn't pass this field back in multi-turn conversations, causing DeepSeek to reject follow-up requests with:

```
400 - The reasoning_content in the thinking mode must be passed back to the API.
```

## The Fix

This proxy sits between Copilot and DeepSeek, stripping `reasoning_content` from both incoming history and outgoing responses. It also disables thinking mode so DeepSeek V4 Pro behaves like a standard chat model.

## Setup

### 1. Clone

```bash
git clone https://github.com/AltusRossouw/deepseek-copilot-proxy.git ~/Projects/deepseek-copilot-proxy
```

### 2. Install dependencies

```bash
pip install fastapi httpx uvicorn
```

### 3. Set your API key

```bash
cp .env.example .env
# Edit .env with your DeepSeek API key
```

### 4. Install the launchd service (macOS)

```bash
# Edit com.deepseek.proxy.plist and replace YOUR_DEEPSEEK_API_KEY with your key
cp com.deepseek.proxy.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.deepseek.proxy.plist
```

The proxy is now running on `http://localhost:4001`.

### 5. Configure VS Code

Open `Cmd+Shift+P` → **"Chat: Open Language Models (JSON)"** and paste:

```json
[
    {
        "name": "DS Proxy",
        "vendor": "customoai",
        "apiKey": "none",
        "models": [
            {
                "id": "ds-pro",
                "name": "DS Pro",
                "url": "http://localhost:4001/chat/completions",
                "toolCalling": true,
                "vision": false,
                "thinking": false,
                "maxInputTokens": 1000000,
                "maxOutputTokens": 8192
            }
        ]
    }
]
```

Then `Cmd+Shift+P` → **"Chat: Manage Language Models"** → enable visibility on **"DS Pro"**.

### 6. Restart VS Code

Select **"DS Pro"** from the Copilot model picker under the **DS Proxy** provider.

## How It Works

```
VS Code Copilot → localhost:4001 → DeepSeek API
                      │
                      ├── Strips reasoning_content from request history
                      ├── Forces model: deepseek-v4-pro
                      ├── Disables thinking mode
                      └── Strips reasoning_content from streaming + non-streaming responses
```
