const OpenAI = require("openai");

function getOpenAI() {
  const apiKey = process.env.OPENAI_API_KEY;
  if (!apiKey || apiKey === "YOUR_OPENAI_API_KEY_HERE") {
    throw new Error(
      "Missing OPENAI_API_KEY. Put your key in .env (see .env.example)."
    );
  }
  return new OpenAI({ apiKey });
}

module.exports = { getOpenAI };

