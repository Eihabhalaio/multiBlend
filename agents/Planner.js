const { getOpenAI } = require("../lib/openaiClient");
const { safeJsonParse } = require("../lib/safeJson");

/**
 * Turns a free-text request into a structured "scene plan".
 * The other agents use this plan to generate Blender actions.
 */
exports.createPlan = async (prompt) => {
  const openai = getOpenAI();

  const completion = await openai.chat.completions.create({
    model: "gpt-4o-mini",
    messages: [
      {
        role: "system",
        content:
          "You are a Blender scene planner. Convert the user's request into a compact JSON plan.\n\n" +
          "Return ONLY valid JSON (no markdown).\n\n" +
          "Schema (example keys):\n" +
          "{\n" +
          '  "style": "realistic|stylized|lowpoly|anime|... ",\n' +
          '  "mood": "warm|dark|... ",\n' +
          '  "scene": {\n' +
          '    "objects": [\n' +
          '      { "id": "main_subject", "type": "cube|sphere|plane|cylinder|cone|torus|custom", "name": "optional", "location": [0,0,0], "rotation_euler": [0,0,0], "scale": [1,1,1] }\n' +
          "    ],\n" +
          '    "camera": { "location": [0,0,0], "look_at": [0,0,0], "lens_mm": 50 },\n' +
          '    "lighting": { "preset": "studio|sunset|night|...", "lights": [] },\n' +
          '    "materials": [ { "object_id": "main_subject", "base_color": [1,1,1], "metallic": 0, "roughness": 0.5 } ]\n' +
          "  }\n" +
          "}\n\n" +
          "Rules:\n" +
          "- Use meters and radians (Blender defaults).\n" +
          "- Keep arrays numeric.\n" +
          "- If user doesn't specify, choose sensible defaults.\n"
      },
      { role: "user", content: prompt }
    ],
    response_format: { type: "json_object" }
  });

  const raw = completion.choices?.[0]?.message?.content ?? "{}";
  const plan = safeJsonParse(raw, {});

  // Minimal normalization
  if (!plan.scene) plan.scene = {};
  if (!Array.isArray(plan.scene.objects)) plan.scene.objects = [];
  if (!Array.isArray(plan.scene.materials)) plan.scene.materials = [];
  if (!plan.scene.lighting) plan.scene.lighting = { preset: "studio", lights: [] };
  if (!plan.scene.camera) plan.scene.camera = { location: [3, -3, 2], look_at: [0, 0, 0], lens_mm: 50 };

  return plan;
};

