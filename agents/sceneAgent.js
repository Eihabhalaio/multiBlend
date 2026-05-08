const { getOpenAI } = require("../lib/openaiClient");
const { safeJsonParse } = require("../lib/safeJson");

/**
 * Generates scene construction actions (mesh primitives, transforms, camera).
 * Returns: Array<Action>
 */
exports.generateScene = async (plan) => {
  const openai = getOpenAI();

  const completion = await openai.chat.completions.create({
    model: "gpt-4o-mini",
    messages: [
      {
        role: "system",
        content:
          "You generate Blender scene actions as JSON.\n\n" +
          "Return ONLY valid JSON of the form:\n" +
          '{ "actions": [ ... ] }\n\n' +
          "Allowed action types:\n" +
          '- {"type":"clear_scene"}\n' +
          '- {"type":"add_object","object_type":"cube|sphere|plane|cylinder|cone|torus","name":"MyObject","location":[x,y,z],"rotation_euler":[rx,ry,rz],"scale":[sx,sy,sz]}\n' +
          '- {"type":"set_camera","location":[x,y,z],"look_at":[x,y,z],"lens_mm":50}\n\n' +
          "Rules:\n" +
          "- Prefer using plan.scene.objects and plan.scene.camera.\n" +
          "- If object_type is unknown, approximate with cube.\n" +
          "- Always start with clear_scene.\n"
      },
      {
        role: "user",
        content: JSON.stringify(plan)
      }
    ],
    response_format: { type: "json_object" }
  });

  const raw = completion.choices?.[0]?.message?.content ?? "{}";
  const parsed = safeJsonParse(raw, { actions: [] });
  const actions = Array.isArray(parsed.actions) ? parsed.actions : [];

  // Basic guardrails: ensure we always clear scene first.
  if (!actions.length || actions[0]?.type !== "clear_scene") {
    actions.unshift({ type: "clear_scene" });
  }

  return actions;
};

