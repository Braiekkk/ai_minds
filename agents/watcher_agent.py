import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from agents.pdf_agent   import PDFAgent
from agents.image_agent import ImageAgent
from agents.audio_agent import AudioAgent
from agents.text_agent  import TextAgent
from config import PDF_EXTS, IMAGE_EXTS, AUDIO_EXTS, TEXT_EXTS


class AutoMemHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        # Brief wait to ensure file is fully written to disk
        time.sleep(1.0)
        self._dispatch(event.src_path)

    def on_moved(self, event):
        """Catch files moved/saved into a watched folder."""
        if event.is_directory:
            return
        time.sleep(0.5)
        self._dispatch(event.dest_path)

    def _dispatch(self, file_path: str):
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in (PDF_EXTS | IMAGE_EXTS | AUDIO_EXTS | TEXT_EXTS):
            return  # silently ignore unsupported types

        print(f"\n[Watcher] ──────────────────────────────────────")
        print(f"[Watcher] New file: {file_path}")

        try:
            if ext in PDF_EXTS:
                PDFAgent().process(file_path)
            elif ext in IMAGE_EXTS:
                ImageAgent().process(file_path)
            elif ext in AUDIO_EXTS:
                AudioAgent().process(file_path)
            elif ext in TEXT_EXTS:
                TextAgent().process(file_path)
        except Exception as e:
            print(f"[Watcher] Error processing file: {e}")


class WatcherAgent:
    def __init__(self, watch_dirs: list[str]):
        self.watch_dirs = [d for d in watch_dirs if os.path.isdir(d)]
        missing = [d for d in watch_dirs if not os.path.isdir(d)]
        if missing:
            print(f"[Watcher] Skipping missing dirs: {missing}")

    def run(self):
        if not self.watch_dirs:
            print("[Watcher] No valid directories to watch. Check config.py.")
            return

        observer = Observer()
        handler  = AutoMemHandler()
        for d in self.watch_dirs:
            observer.schedule(handler, d, recursive=False)
            print(f"[Watcher] Watching: {d}")

        observer.start()
        print("[Watcher] Running. Files dropped in watched folders will be")
        print("[Watcher] processed automatically. Reports → data/outputs/")
        print("[Watcher] Press Ctrl+C to stop.\n")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            print("\n[Watcher] Stopped.")
        observer.join()
