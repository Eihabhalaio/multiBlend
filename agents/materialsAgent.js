const { getOpenAI } = require("../lib/openaiClient");
const { safeJsonParse } = require("../lib/safeJson");

/**
 * Generates material actions.
 * Returns: Array<Action>
 */
exports.generateMaterials = async (plan) => {
  const openai = getOpenAI();

  const completion = await openai.chat.completions.create({
    model: "gpt-4o-mini",
    messages: [
      {
        role: "system",
        content:
          "You generate Blender material actions as JSON.\n\n" +
          "Return ONLY valid JSON of the form:\n" +
          '{ "actions": [ ... ] }\n\n' +
          "Allowed action types:\n" +
          '- {"type":"apply_material","target":"ObjectName","material_name":"Mat","base_color":[r,g,b, a],"metallic":0.0,"roughness":0.5,"emission_color":[r,g,b],"emission_strength":0.0}\n\n' +
          "Rules:\n" +
          "- Use target names that exist from scene actions.\n" +
          "- If unknown, target 'Active'.\n"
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

