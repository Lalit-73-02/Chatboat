from typing import Dict, List


class ConversationMemory:
    """Maintains multi-turn conversation context with a sliding window."""

    def __init__(self, max_turns: int = 10):
        # 1 turn = 1 user message + 1 assistant reply (max 2 * max_turns messages)
        self.max_messages = max_turns * 2
        self.messages: List[Dict[str, str]] = []

    def add_user_message(self, content: str) -> None:
        self._add("user", content)

    def add_assistant_message(self, content: str) -> None:
        self._add("assistant", content)

    def _add(self, role: str, content: str) -> None:
        text = content.strip()
        if not text:
            return
        self.messages.append({"role": role, "content": text})
        self._trim()

    def _trim(self) -> None:
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages :]

    def get_messages(self) -> List[Dict[str, str]]:
        return list(self.messages)

    def clear(self) -> None:
        self.messages.clear()

    def __len__(self) -> int:
        return len(self.messages)
