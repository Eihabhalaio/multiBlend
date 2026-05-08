# Belender MCP (Multi-Agent Blender Scene Generator)

This project runs a **WebSocket server** that takes a natural-language prompt and returns a structured list of **Blender actions** (scene, lighting, materials). A Blender add-on is included to send prompts and apply the returned actions.

## Quick start

1) Install dependencies

```bash
npm install
```

2) Create `.env`

Copy `.env.example` to `.env` and set:

```bash
OPENAI_API_KEY=...
```

3) Run the server

```bash
npm run start
```

Server: `ws://localhost:3000`

## WebSocket protocol

### Client → Server

```json
{ "type": "prompt", "content": "A red cube on a plane with studio lighting" }
```

### Server → Client

```json
{
  "type": "scene_instructions",
  "actions": [
    { "type": "clear_scene" },
    { "type": "add_object", "object_type": "cube", "name": "Cube", "location": [0,0,1] },
    { "type": "add_light", "light_type": "SUN", "energy": 5 },
    { "type": "apply_material", "target": "Cube", "base_color": [1,0,0,1] }
  ]
}
```

If there is an error:

```json
{ "error": "message" }
```

## Blender integration

See: `blender_addon/INSTALL.md`

## Notes / Security

- **Do not commit your `.env`**. This repo includes a `.gitignore` that ignores it.
- If you previously committed or shared an API key, rotate it immediately.

