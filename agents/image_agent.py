import os
from agents.memory_agent import MemoryAgent
from agents.reasoning_agent import ReasoningAgent


def _ocr(file_path: str) -> str:
    try:
        import pytesseract
        from PIL import Image
        return pytesseract.image_to_string(Image.open(file_path)).strip()
    except ImportError:
        return ""
    except Exception as e:
        print(f"[Image Agent] OCR error: {e}")
        return ""


def _metadata(file_path: str) -> str:
    try:
        from PIL import Image
        with Image.open(file_path) as img:
            w, h = img.size
            info = f"{img.format or 'IMG'} {w}x{h}px mode={img.mode}"
            try:
                exif = img._getexif()
                if exif:
                    tags = {271: "Make", 272: "Model", 306: "DateTime"}
                    extras = [f"{lbl}: {exif[tid]}" for tid, lbl in tags.items() if tid in exif]
                    if extras:
                        info += " | " + ", ".join(extras)
            except Exception:
                pass
            return info
    except Exception as e:
        return f"Image (error: {e})"


class ImageAgent:
    def process(self, file_path: str):
        filename = os.path.basename(file_path)
        print(f"[Image Agent] Processing '{filename}'...")

        meta = _metadata(file_path)
        ocr  = _ocr(file_path)

        if ocr:
            print(f"[Image Agent] OCR extracted {len(ocr)} chars.")
            content = f"[Image: {filename}]\nMetadata: {meta}\nExtracted text:\n{ocr}"
        else:
            print("[Image Agent] No text found via OCR.")
            content = f"[Image: {filename}]\nMetadata: {meta}\nNo readable text detected."

        MemoryAgent().store(content, source="Image", filename=filename)

        # Trigger autonomous reasoning
        ReasoningAgent().process(content, filename, source="Image")
