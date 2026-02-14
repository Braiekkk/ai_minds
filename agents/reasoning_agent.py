import json
import os
import urllib.request
from datetime import datetime

from config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT, OUTPUT_DIR
from agents.memory_agent import MemoryAgent


# ─── Ollama helpers ───────────────────────────────────────────────────────────

def _ollama_available() -> bool:
    try:
        urllib.request.urlopen("http://localhost:11434", timeout=2)
        return True
    except Exception:
        return False


def _ask(prompt: str, model: str = OLLAMA_MODEL) -> str:
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request(
        OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=OLLAMA_TIMEOUT) as resp:
        return json.loads(resp.read()).get("response", "").strip()


# ─── Extractive fallbacks (no LLM needed) ────────────────────────────────────

def _extractive_summary(content: str) -> str:
    """Return first ~500 chars as a basic summary."""
    sentences = content.replace("\n", " ").split(". ")
    result, total = [], 0
    for s in sentences:
        if total + len(s) > 500:
            break
        result.append(s)
        total += len(s)
    return ". ".join(result).strip() + ("." if result else "")


def _extractive_actions(content: str) -> list[str]:
    """Extract lines that look like action items."""
    keywords = ["todo", "to-do", "action", "follow up", "must", "need to",
                "should", "deadline", "due", "complete", "schedule", "send",
                "review", "confirm", "check", "update", "prepare", "submit"]
    actions = []
    for line in content.splitlines():
        low = line.lower().strip()
        if any(kw in low for kw in keywords) and len(line.strip()) > 10:
            actions.append(line.strip())
    return actions[:10]


# ─── Main ReasoningAgent ─────────────────────────────────────────────────────

class ReasoningAgent:
    def __init__(self):
        self.memory = MemoryAgent()
        self._has_ollama = None

    def _ollama(self) -> bool:
        if self._has_ollama is None:
            self._has_ollama = _ollama_available()
            if self._has_ollama:
                print("[Reasoning] Ollama detected — using LLM for analysis.")
            else:
                print("[Reasoning] Ollama not running — using extractive analysis.")
        return self._has_ollama

    # ── Section generators ───────────────────────────────────────────────────

    def _gen_summary(self, content: str, filename: str) -> str:
        if self._ollama():
            try:
                return _ask(
                    f"You are a file analysis assistant.\n"
                    f"File: {filename}\n\n"
                    f"Content:\n{content[:3000]}\n\n"
                    f"Write a clear, concise summary (3-5 sentences) of what this file contains "
                    f"and its main purpose. Do not include preamble."
                )
            except Exception as e:
                print(f"[Reasoning] Summary LLM failed: {e}")
        return _extractive_summary(content)

    def _gen_key_points(self, content: str) -> list[str]:
        if self._ollama():
            try:
                raw = _ask(
                    f"Extract exactly 5 key points from the following content. "
                    f"Format as a plain numbered list (1. ... 2. ... etc). No preamble.\n\n"
                    f"Content:\n{content[:3000]}"
                )
                points = []
                for line in raw.splitlines():
                    line = line.strip()
                    if line and line[0].isdigit():
                        points.append(line.lstrip("0123456789.-) "))
                return points[:5] if points else [raw[:400]]
            except Exception as e:
                print(f"[Reasoning] Key points LLM failed: {e}")
        # Extractive fallback: return first 5 non-empty lines of substance
        lines = [l.strip() for l in content.splitlines() if len(l.strip()) > 40]
        return lines[:5]

    def _gen_action_items(self, content: str) -> list[str]:
        if self._ollama():
            try:
                raw = _ask(
                    f"Read the following content and list any action items, tasks, "
                    f"deadlines, or things that need to be done. "
                    f"If there are none, write 'No action items found.' "
                    f"Format as a plain numbered list. No preamble.\n\n"
                    f"Content:\n{content[:3000]}"
                )
                if "no action" in raw.lower() and len(raw) < 80:
                    return []
                items = []
                for line in raw.splitlines():
                    line = line.strip()
                    if line and line[0].isdigit():
                        items.append(line.lstrip("0123456789.-) "))
                return items[:10]
            except Exception as e:
                print(f"[Reasoning] Action items LLM failed: {e}")
        return _extractive_actions(content)

    def _gen_connections(self, content: str, filename: str) -> list[dict]:
        related = self.memory.find_related(content[:1000], exclude_filename=filename)
        if not related:
            return []

        connections = []
        if self._ollama():
            for mem in related:
                try:
                    relation = _ask(
                        f"In one sentence, explain the connection between these two pieces of content.\n\n"
                        f"New file: {content[:500]}\n\n"
                        f"Past memory [{mem['filename']}]: {mem['content'][:500]}\n\n"
                        f"Connection:"
                    )
                    connections.append({"filename": mem["filename"],
                                        "source": mem["source"],
                                        "relation": relation.strip()})
                except Exception:
                    connections.append({"filename": mem["filename"],
                                        "source": mem["source"],
                                        "relation": "(related content found — install Ollama for details)"})
        else:
            for mem in related:
                connections.append({"filename": mem["filename"],
                                    "source": mem["source"],
                                    "relation": "(related content — run Ollama for detailed connections)"})
        return connections

    # ── Report writer ────────────────────────────────────────────────────────

    def _write_report(self, filename: str, source: str, content: str,
                      summary: str, key_points: list, actions: list,
                      connections: list) -> str:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        safe_name = os.path.splitext(filename)[0].replace(" ", "_")
        report_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{safe_name}.md"
        report_path = os.path.join(OUTPUT_DIR, report_name)

        lines = [
            f"# AutoMem Report: {filename}",
            f"",
            f"**Processed:** {ts}  |  **Type:** {source}  |  **File:** `{filename}`",
            f"",
            f"---",
            f"",
            f"## Summary",
            f"",
            summary,
            f"",
            f"---",
            f"",
            f"## Key Points",
            f"",
        ]
        if key_points:
            for i, pt in enumerate(key_points, 1):
                lines.append(f"{i}. {pt}")
        else:
            lines.append("_No key points extracted._")

        lines += ["", "---", "", "## Action Items", ""]
        if actions:
            for i, a in enumerate(actions, 1):
                lines.append(f"- [ ] {a}")
        else:
            lines.append("_No action items found._")

        lines += ["", "---", "", "## Connections to Past Files", ""]
        if connections:
            for c in connections:
                lines.append(f"**{c['filename']}** _(_{c['source']}_)_")
                lines.append(f"> {c['relation']}")
                lines.append("")
        else:
            lines.append("_No related files found in memory yet._")

        lines += ["", "---", "", "_Generated automatically by AutoMem AI_"]

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return report_path

    # ── Public entry point ───────────────────────────────────────────────────

    def process(self, content: str, filename: str, source: str):
        """Called automatically when a new file is ingested. No user input needed."""
        print(f"[Reasoning] Analyzing '{filename}'...")

        summary     = self._gen_summary(content, filename)
        key_points  = self._gen_key_points(content)
        actions     = self._gen_action_items(content)
        connections = self._gen_connections(content, filename)

        report_path = self._write_report(
            filename, source, content,
            summary, key_points, actions, connections
        )

        print(f"[Reasoning] ✓ Report saved → {report_path}")
        return report_path
