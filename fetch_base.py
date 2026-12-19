"""Fetch the exact upstream Q4_K_M base. No inference or execution."""
import hashlib
from pathlib import Path
import shutil
import tempfile
import urllib.request

URL = ("https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/"
       "91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf")
SHA = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"

def verify(file):
    digest = hashlib.sha256()
    with file.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != SHA:
        raise ValueError("Unexpected SHA-256; do not load this file")

if __name__ == "__main__":
    target = Path("base.gguf")
    if target.exists():
        verify(target)
    else:
        with tempfile.TemporaryDirectory(dir=".") as tmp:
            path = Path(tmp) / "base.partial"
            with urllib.request.urlopen(URL, timeout=90) as src, path.open("xb") as out:
                if not src.geturl().startswith("https://"):
                    raise ValueError("Only HTTPS redirects are supported")
                shutil.copyfileobj(src, out)
            verify(path)
            target.hardlink_to(path)
    print("Verified", target, SHA)
