# Belender MCP Blender Add-on

## 1) Start the server

From the project folder:

```bash
npm install
# put your OPENAI_API_KEY in .env
npm run start
```

Server URL: `ws://localhost:3000`

## 2) Install the add-on in Blender

1. Blender → **Edit** → **Preferences** → **Add-ons**
2. Click **Install...**
3. Select `belender_mcp_addon.py`
4. Enable **Belender MCP (WebSocket)**

You should now see: **View3D → Sidebar → Belender → Belender MCP**

## 3) Install Python dependency inside Blender (one-time)

The add-on uses `websocket-client` (sync WebSocket library).

### Option A (recommended): from Blender's Python Console

Run:

```python
import sys, subprocess
subprocess.check_call([sys.executable, "-m", "pip", "install", "websocket-client"])
```

### Option B: from terminal (using Blender's bundled python)

Find Blender's python path (varies by OS/version), then run:

```bash
<blender_python> -m pip install websocket-client
```

## 4) Use it

1. Ensure the server is running
2. In the panel, keep **Server URL** as `ws://localhost:3000`
3. Write a prompt
4. Click **Generate Scene**

