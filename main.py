import os
from config import WATCH_DIRS, OUTPUT_DIR, DB_DIR

if __name__ == "__main__":
    # Ensure required directories exist
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(DB_DIR, exist_ok=True)
    os.makedirs("data/watch_folder", exist_ok=True)

    print("=" * 52)
    print("  AutoMem AI — Autonomous Multi-Agent System")
    print("=" * 52)
    print(f"  Watching: {', '.join(WATCH_DIRS)}")
    print(f"  Reports  → {OUTPUT_DIR}/")
    print("=" * 52 + "\n")

    # ── Pre-warm the embedding model BEFORE watching starts ──────────────
    # ChromaDB downloads ~80MB on first use. Doing it here means the
    # download completes fully before any file ever needs to be stored.
    print("[Startup] Initialising memory database...")
    print("[Startup] First run: downloading embedding model (~80MB). Please wait...")
    from agents.memory_agent import MemoryAgent
    MemoryAgent()   # triggers download + caches model; instant on subsequent runs
    print("[Startup] Memory database ready.\n")
    # ─────────────────────────────────────────────────────────────────────

    from agents.watcher_agent import WatcherAgent
    watcher = WatcherAgent(watch_dirs=WATCH_DIRS)
    watcher.run()
