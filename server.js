require("dotenv").config();
const WebSocket = require("ws");

const planner = require("./agents/planner");
const sceneAgent = require("./agents/sceneAgent");
const lightingAgent = require("./agents/lightingAgent");
const materialsAgent = require("./agents/materialsAgent");

const wss = new WebSocket.Server({ port: 3000 });

console.log("✅ MCP Multi-Agent Server running on ws://localhost:3000");

wss.on("connection", (ws) => {
  ws.on("message", async (message) => {
    try {
      const data = JSON.parse(message.toString("utf8"));

      if (data.type === "prompt") {
        if (!data.content || typeof data.content !== "string") {
          throw new Error("Invalid payload: expected {type:'prompt', content:string}");
        }

        const plan = await planner.createPlan(data.content);

        const [scene, lighting, materials] = await Promise.all([
          sceneAgent.generateScene(plan),
          lightingAgent.generateLighting(plan),
          materialsAgent.generateMaterials(plan)
        ]);

        const response = {
          type: "scene_instructions",
          actions: [
            ...scene,
            ...lighting,
            ...materials
          ]
        };

        ws.send(JSON.stringify(response));
      } else if (data.type === "ping") {
        ws.send(JSON.stringify({ type: "pong" }));
      }
    } catch (err) {
      ws.send(JSON.stringify({ error: err.message }));
    }
  });
});
