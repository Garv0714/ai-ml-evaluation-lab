"""Restore the exact original inputs to data/raw without replacing existing files."""
import hashlib
from pathlib import Path
from subprocess import CalledProcessError, check_output

DEST = Path(__file__).resolve().parents[1] / "data/raw"
BASE = "https://www.insiderone.in/work-samples/ai-ml/"
EXPECTED = {
    "job-descriptions-tagged.csv": "7822ec510c9fdc4435b7d29db01357386f4dfa125d86185485967b82b568867d",
    "skill-list.csv": "9f78f1822dce52cbe2492b54c70006fad7a77334e1b074411f4e28db982fcec2",
}


def fetch():
    DEST.mkdir(parents=True, exist_ok=True)
    for name, digest in EXPECTED.items():
        path = DEST / name
        if path.exists():
            data = path.read_bytes()
        else:
            data = check_output(["curl", "--fail", "--silent", "--show-error", "--location",
                                 "--max-time", "30", BASE + name])
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"Checksum mismatch for {name}. Restore the original upload in data/raw.")
        if not path.exists():
            with path.open("xb") as handle:
                handle.write(data)
        print(f"Verified {name}")


if __name__ == "__main__":
    try:
        fetch()
    except (CalledProcessError, OSError) as error:
        raise SystemExit(f"Could not restore inputs: {error}. Copy the original files into data/raw.")
