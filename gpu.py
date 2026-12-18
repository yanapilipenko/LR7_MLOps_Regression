"""Start the official CUDA build in Colab and return its profile path."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess as sp
import time
import urllib.request

RELEASE = "https://github.com/ggml-org/llama.cpp/releases/download/b12395/"
ARCHIVE = "llama-b12395-bin-ubuntu-cuda-12.8-x64.tar.gz"
CHECKSUMS = {ARCHIVE: "5c3f62212e3e5fc115a2256715476a333c1ac151a48f7f650c0b07f63f6c856b",
             "cudart-"+ARCHIVE: "80c2fe703af0ada02d4745f249989e1d3a5aa37abd78d1af013acae44ad3a35a"}


def fetch(url, dest, digest):
    if not dest.exists():
        sp.run(["curl","-fsSL","--retry","3","-o",str(dest)+".part",url],check=True)
        Path(str(dest)+".part").replace(dest)
    with dest.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
            raise ValueError(f"Checksum mismatch: {dest}")
    print("Verified",dest,flush=True)


def start():
    base = Path("/content")
    gpu = sp.check_output(["nvidia-smi","--query-gpu=name","--format=csv,noheader"],text=True).strip()
    folder = base/"cuda7"
    folder.mkdir(exist_ok=True)
    for name,digest in CHECKSUMS.items():
        fetch(RELEASE+name,base/name,digest)
        sp.run(["tar","xzf",base/name,"-C",folder],check=True)
    exe = next(folder.rglob("llama-server"))
    libs = sorted({str(p.parent) for p in folder.rglob("*.so*")})
    env = dict(os.environ, LD_LIBRARY_PATH=":".join(libs+[os.getenv("LD_LIBRARY_PATH","")]))
    cfg = json.loads(Path("config.json").read_text())
    weights = base/cfg["weights"]
    fetch(f"https://huggingface.co/{cfg['repository']}/resolve/{cfg['revision']}/{weights.name}",
          weights,cfg["weights_sha256"])
    cfg.update(device=gpu,server="llama.cpp b12395 CUDA 12.8",
               server_flags="--alias Qwen3-4B-Instruct-2507 --host 127.0.0.1 --port 18084 -c 16384 -np 1 -ngl 99 --jinja --no-context-shift --cache-prompt")
    profile=base/"lr7-gpu.json"
    profile.write_text(json.dumps(cfg,indent=2))
    log=base/"lr7-server.log"
    with log.open("w") as f:
        proc=sp.Popen([exe,"-m",weights,*shlex.split(cfg["server_flags"])],env=env,stdout=f,stderr=sp.STDOUT)
    for _ in range(120):
        if proc.poll() is not None:
            raise RuntimeError(log.read_text()[-2000:])
        try:
            with urllib.request.urlopen("http://127.0.0.1:18084/health",timeout=2) as r:
                if json.load(r)["status"]=="ok":
                    break
        except OSError:
            time.sleep(2)
    else:
        raise TimeoutError(log.read_text()[-1000:])
    assert str(proc.pid) in sp.check_output(["nvidia-smi","--query-compute-apps=pid","--format=csv,noheader"],text=True).split()
    print(gpu,proc.pid)
    return proc,profile
