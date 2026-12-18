"""Start the pinned llama.cpp build with verified GGUF weights."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
import urllib.request

cfg = json.loads(Path("config.json").read_text())
weights = Path(cfg["weights"])
if not weights.exists():
    url = f"https://huggingface.co/{cfg['repository']}/resolve/{cfg['revision']}/{weights}"
    urllib.request.urlretrieve(url, weights.with_suffix(".partial"))
    weights.with_suffix(".partial").replace(weights)
with weights.open("rb") as f:
    if hashlib.file_digest(f,"sha256").hexdigest() != cfg["weights_sha256"]:
        raise SystemExit("Incorrect GGUF checksum. Check " + str(weights))
server = sys.argv[1] if len(sys.argv)>1 else "llama-server"
subprocess.run([server,"-m",str(weights),*shlex.split(cfg["server_flags"])],check=True)
