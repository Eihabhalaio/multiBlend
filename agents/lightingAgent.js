const { getOpenAI } = require("../lib/openaiClient");
const { safeJsonParse } = require("../lib/safeJson");

/**
 * Generates lighting actions (lights + world).
 * Returns: Array<Action>
 */
exports.generateLighting = async (plan) => {
  const openai = getOpenAI();

  const completion = await openai.chat.completions.create({
    model: "gpt-4o-mini",
    messages: [
      {
        role: "system",
        content:
          "You generate Blender lighting actions as JSON.\n\n" +
          "Return ONLY valid JSON of the form:\n" +
          '{ "actions": [ ... ] }\n\n' +
          "Allowed action types:\n" +
          '- {"type":"add_light","light_type":"SUN|POINT|SPOT|AREA","name":"Key","location":[x,y,z],"rotation_euler":[rx,ry,rz],"energy":5.0,"color":[1,1,1]}\n' +
          '- {"type":"set_world","color":[r,g,b],"strength":1.0}\n\n' +
          "Rules:\n" +
          "- Keep it simple: 1-3 lights.\n" +
          "- If plan.scene.lighting.preset exists, follow it.\n"
      },
      { role: "user", content: JSON.stringify(plan) }
    ],
    response_format: { type: "json_object" }
  });

  const raw = completion.choices?.[0]?.message?.content ?? "{}";
  const parsed = safeJsonParse(raw, { actions: [] });
  const actions = Array.isArray(parsed.actions) ? parsed.actions : [];

  return actions;
};

