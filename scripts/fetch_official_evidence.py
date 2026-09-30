"""Download public reference text only; never execute upstream code or read shots."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1] / "docs/references/official"
ROOT.mkdir(parents=True, exist_ok=True)
records = []


def fetch(url, destination):
    try:
        with urlopen(Request(url, headers={"User-Agent": "DigiTwin-evidence-review"}), timeout=40) as response:
            data = response.read()
            resolved_url = response.url
        path = ROOT / destination
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        records.append({"url": url, "resolved_url": resolved_url,
                        "path": str(path.relative_to(ROOT)), "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(), "status": "downloaded"})
        print(destination, len(data), flush=True)
        return data
    except Exception as error:
        records.append({"url": url, "path": destination, "status": "unavailable", "error": str(error)})
        print(destination, str(error), flush=True)
        return None


files = {
    "itu_dode_demo": ["README.md", "ITU data - signal.csv", "freq_main_processing.py",
                      "model_traning_eval.py", "util/basic_processor.py", "util/file_process.py",
                      "util/high_freq_process.py", "util/ip_error_process.py",
                      "util/rotating_mode_std_processor.py", "data/readme.md",
                      "freq_main_processing.ipynb", "model_traning_eval.ipynb"],
    "jddb": ["code/JDDB/jddb/processor/signal.py",
             "code/JDDB/jddb/processor/basic_processors/resampling_processor.py",
             "code/JDDB/jddb/processor/basic_processors/trim_processor.py",
             "code/JDDB/jddb/processor/basic_processors/clip_processor.py",
             "code/JDDB/jddb/processor/readme.md", "code/JDDB/jddb/file_repo/readme.md",
             "code/JDDB/jddb/performance/readme.md", "Examples/code/basic_processor.py"],
}
for repo, paths in files.items():
    commit_bytes = fetch(f"https://api.github.com/repos/jtext-103/{repo}/commits/master", f"{repo}/commit.json")
    if commit_bytes is None:
        continue
    commit = json.loads(commit_bytes)["sha"]
    for path in paths:
        fetch(f"https://raw.githubusercontent.com/jtext-103/{repo}/{commit}/{quote(path)}", f"{repo}/{path}")

fetch("https://docs.google.com/spreadsheets/d/1iQk_qexTwmU3ybUgXBORUEjzxrTQRTdw8roCBDTEmpA/edit?usp=sharing", "signal_sheet.html")
fetch("https://docs.google.com/spreadsheets/d/1iQk_qexTwmU3ybUgXBORUEjzxrTQRTdw8roCBDTEmpA/gviz/tq?tqx=out:csv", "signal_sheet.csv")
history = fetch("https://api.github.com/repos/jtext-103/jddb/commits?until=2023-11-12T23:59:59Z&per_page=1", "jddb/challenge_history.json")
if history:
    historical_commit = json.loads(history)[0]["sha"]
    for path in files["jddb"]:
        fetch(f"https://raw.githubusercontent.com/jtext-103/jddb/{historical_commit}/{quote(path)}", f"jddb_challenge/{path}")
(ROOT / "retrieval_manifest.json").write_text(json.dumps({"retrieved_at_utc": datetime.now(timezone.utc).isoformat(), "sources": records}, indent=2), encoding="utf-8")
