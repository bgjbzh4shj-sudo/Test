import anthropic
from jarvis.config import ANTHROPIC_API_KEY, SYSTEM_PROMPT, MODEL, MAX_TOKENS


class Brain:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.history = []

    def chat(self, user_message: str, context: str = "") -> str:
        content = user_message
        if context:
            content = f"{user_message}\n\n[Kontext/Tool-Ergebnis]:\n{context}"

        self.history.append({"role": "user", "content": content})

        response = self.client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=self.history,
        )

        reply = response.content[0].text
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def clear(self):
        self.history = []
