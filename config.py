import os
import pathlib

# ─────────────────────────────────────────────
# DIRECTORIES TO WATCH  (edit these paths)
# ─────────────────────────────────────────────
WATCH_DIRS = [
    str(pathlib.Path.home() / "Desktop"),
    str(pathlib.Path.home() / "Downloads"),
    "data/watch_folder",          # local drop-in folder (always watched)
]

# Where generated reports are saved
OUTPUT_DIR = "data/outputs"

# Where the vector memory database lives
DB_DIR = "db"

# ─────────────────────────────────────────────
# OLLAMA SETTINGS  (local LLM, free)
# ─────────────────────────────────────────────
OLLAMA_URL  = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "mistral"          # or llama3, phi3, gemma, etc.
OLLAMA_TIMEOUT = 120              # seconds per LLM call

# ─────────────────────────────────────────────
# FILE TYPES
# ─────────────────────────────────────────────
PDF_EXTS   = {".pdf"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tiff"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}
TEXT_EXTS  = {".txt", ".md"}
ALL_SUPPORTED = PDF_EXTS | IMAGE_EXTS | AUDIO_EXTS | TEXT_EXTS

# ─────────────────────────────────────────────
# MEMORY SETTINGS
# ─────────────────────────────────────────────
CHUNK_SIZE   = 2000    # chars per memory chunk
MAX_MEMORIES = 1000    # hard cap before oldest are trimmed
TOP_K        = 5       # how many past memories to surface for connections
