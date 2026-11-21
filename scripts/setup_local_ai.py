"""Download the official portable Windows Ollama runtime into .local-ai/."""
import hashlib
from pathlib import Path
import sys
import zipfile

import requests


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / ".local-ai" / "runtime"


def main():
    if sys.platform != "win32":
        raise SystemExit("This setup helper is for Windows. Install Ollama from https://ollama.com/download.")
    if (RUNTIME / "ollama.exe").exists():
        print("Portable Ollama is already installed.", flush=True)
        return
    RUNTIME.mkdir(parents=True, exist_ok=True)
    release = requests.get("https://api.github.com/repos/ollama/ollama/releases/latest", timeout=30)
    release.raise_for_status()
    assets = {item["name"]: item for item in release.json()["assets"]}
    filename = "ollama-windows-amd64.zip"
    archive = RUNTIME.parent / filename
    checksum_response = requests.get(assets["sha256sum.txt"]["browser_download_url"], timeout=30)
    checksum_response.raise_for_status()
    expected = next(line.split()[0] for line in checksum_response.text.splitlines()
                    if line.split() and Path(line.split()[-1].lstrip("*")).name == filename)
    digest = hashlib.sha256()
    print(f"Downloading {release.json()['tag_name']} ({assets[filename]['size'] / 1e9:.1f} GB)...", flush=True)
    with requests.get(assets[filename]["browser_download_url"], stream=True, timeout=(15, 90)) as response:
        response.raise_for_status()
        with archive.open("wb") as output:
            for chunk in response.iter_content(4 * 1024 * 1024):
                output.write(chunk)
                digest.update(chunk)
    if digest.hexdigest().lower() != expected.lower():
        raise SystemExit("Ollama download checksum did not match. Run setup again.")
    print("Checksum verified. Extracting runtime...", flush=True)
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.namelist():
            if not (RUNTIME / member).resolve().is_relative_to(RUNTIME.resolve()):
                raise SystemExit("Unsafe archive path.")
        bundle.extractall(RUNTIME)
    archive.unlink()
    print("Runtime ready. Run scripts/start_local_ai.ps1, then download qwen3:1.7b.", flush=True)


if __name__ == "__main__":
    main()
