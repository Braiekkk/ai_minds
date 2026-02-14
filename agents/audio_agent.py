import os
from agents.memory_agent import MemoryAgent
from agents.reasoning_agent import ReasoningAgent
from config import CHUNK_SIZE


class AudioAgent:
    _model = None

    @classmethod
    def _get_model(cls):
        if cls._model is None:
            try:
                import whisper
                print("[Audio Agent] Loading Whisper model (base)...")
                cls._model = whisper.load_model("base")
            except ImportError:
                raise ImportError("openai-whisper not installed. Run: pip install openai-whisper")
        return cls._model

    def process(self, file_path: str):
        filename = os.path.basename(file_path)
        print(f"[Audio Agent] Transcribing '{filename}'...")

        try:
            result = self._get_model().transcribe(file_path)
            transcript = result.get("text", "").strip()
            language   = result.get("language", "unknown")
        except Exception as e:
            print(f"[Audio Agent] Transcription failed: {e}")
            return

        if not transcript:
            print("[Audio Agent] No speech detected.")
            return

        print(f"[Audio Agent] Transcribed ({language}): {transcript[:80]}...")

        memory = MemoryAgent()
        full_content = f"[Audio: {filename} | Language: {language}]\n{transcript}"
        chunks = [full_content[i:i + CHUNK_SIZE] for i in range(0, len(full_content), CHUNK_SIZE)]
        stored = sum(
            1 for i, chunk in enumerate(chunks)
            if memory.store(f"{chunk} [Part {i+1}/{len(chunks)}]",
                            source="Audio", filename=filename)
        )
        print(f"[Audio Agent] Stored {stored}/{len(chunks)} chunks.")

        # Trigger autonomous reasoning
        ReasoningAgent().process(transcript, filename, source="Audio")
