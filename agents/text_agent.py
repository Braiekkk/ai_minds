import os
from agents.memory_agent import MemoryAgent
from agents.reasoning_agent import ReasoningAgent
from config import CHUNK_SIZE


class TextAgent:
    def process(self, file_path: str):
        filename = os.path.basename(file_path)
        print(f"[Text Agent] Reading '{filename}'...")

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read().strip()
        except Exception as e:
            print(f"[Text Agent] Failed to read: {e}")
            return

        if not content:
            print("[Text Agent] File is empty.")
            return

        memory = MemoryAgent()
        chunks = [content[i:i + CHUNK_SIZE] for i in range(0, len(content), CHUNK_SIZE)]
        stored = sum(
            1 for i, chunk in enumerate(chunks)
            if memory.store(f"[Text: {filename} | Part {i+1}/{len(chunks)}]\n{chunk}",
                            source="Text", filename=filename)
        )
        print(f"[Text Agent] Stored {stored}/{len(chunks)} chunks.")

        # Trigger autonomous reasoning
        ReasoningAgent().process(content, filename, source="Text")
