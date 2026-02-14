import os
import fitz  # PyMuPDF
from agents.memory_agent import MemoryAgent
from agents.reasoning_agent import ReasoningAgent
from config import CHUNK_SIZE


class PDFAgent:
    def process(self, file_path: str):
        filename = os.path.basename(file_path)
        print(f"[PDF Agent] Reading '{filename}'...")

        try:
            text = ""
            with fitz.open(file_path) as doc:
                for page in doc:
                    text += page.get_text()
        except Exception as e:
            print(f"[PDF Agent] Failed to read: {e}")
            return

        text = text.strip()
        if not text:
            print("[PDF Agent] No extractable text (scanned PDF?).")
            return

        memory = MemoryAgent()
        chunks = [text[i:i + CHUNK_SIZE] for i in range(0, len(text), CHUNK_SIZE)]
        stored = sum(
            1 for i, chunk in enumerate(chunks)
            if memory.store(f"[PDF: {filename} | Part {i+1}/{len(chunks)}]\n{chunk}",
                            source="PDF", filename=filename)
        )
        print(f"[PDF Agent] Stored {stored}/{len(chunks)} chunks.")

        # Trigger autonomous reasoning
        ReasoningAgent().process(text, filename, source="PDF")
