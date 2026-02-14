<<<<<<< HEAD
# AutoMem AI — Autonomous Multi-Agent System

A fully autonomous, zero-interaction personal memory system.  
**You run it once. It watches your Desktop and Downloads. Every file that appears gets analyzed automatically and a report is generated — no prompts, no typing, no chatbot.**

---

## How it works

```
Your Desktop / Downloads / watch_folder
           ↓  (new file detected automatically)
    WatcherAgent
           ↓
    PDF / Image / Audio / Text Agent   ← extracts content locally
           ↓
    MemoryAgent (ChromaDB)             ← stores with semantic embeddings
           ↓
    ReasoningAgent                     ← autonomously generates:
           ├── Summary
           ├── Key points
           ├── Action items
           └── Connections to past files
           ↓
    data/outputs/<timestamp>_<filename>.md   ← report appears here
```

---

## Setup

```bash
pip install -r requirements.txt
```

No API keys. No accounts. No cost.

---

## Optional: Better analysis with Ollama (local LLM)

Without Ollama, reports are generated using extractive analysis (still useful).  
With Ollama, reports use a real local LLM for natural-language summaries and insights.

```bash
# Install from https://ollama.com, then:
ollama pull mistral
```

AutoMem detects Ollama automatically. No config needed.  
Swap the model in `config.py` → `OLLAMA_MODEL = "llama3"` (or phi3, gemma, etc.)

---

## Run

```bash
python main.py
```

That's it. Leave it running in the background.  
Every time a supported file appears in your Desktop, Downloads, or `data/watch_folder/`, it gets processed automatically and a Markdown report appears in `data/outputs/`.

---

## What gets watched

Configured in `config.py`:
- `~/Desktop`
- `~/Downloads`
- `data/watch_folder/` (manual drop-in, always included)

Add or remove any directories you want in `WATCH_DIRS`.

---

## Supported file types

| Type   | Extensions                              | Engine              |
|--------|-----------------------------------------|---------------------|
| PDF    | `.pdf`                                  | PyMuPDF             |
| Images | `.png` `.jpg` `.jpeg` `.gif` `.webp` `.bmp` | pytesseract OCR |
| Audio  | `.wav` `.mp3` `.m4a` `.flac` `.ogg`     | OpenAI Whisper      |
| Text   | `.txt` `.md`                            | Direct read         |

---

## Example output report

```markdown
# AutoMem Report: meeting_notes.txt
Processed: 2025-02-14 10:32:01 | Type: Text

## Summary
Meeting discussed Q1 hiring targets and ML pipeline improvements...

## Key Points
1. Three new ML engineer positions opening in March
2. Pipeline latency reduced by 40% after caching fix
...

## Action Items
- [ ] Send revised JD to recruiter by Friday
- [ ] Schedule architecture review for Feb 20

## Connections to Past Files
**q1_roadmap.pdf** (PDF)
> Both documents reference the same ML pipeline initiative from January planning.
```
=======
# ai_minds
>>>>>>> 3ad733d491e5854bbce46445b0a0f3889caf809c
