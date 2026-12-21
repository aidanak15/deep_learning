"""Read-only checks for the saved notebook and the latest local Git commit."""
import json
from pathlib import Path
import subprocess

nb = Path("DLC_Assignment_1.ipynb")
def inspect(data):
    cells = json.loads(data)["cells"]
    source = lambda c: "".join(c["source"])
    code = [c for c in cells if c["cell_type"] == "code" and source(c).strip()]
    errors = [i for i,c in enumerate(cells, 1) if any(o.get("output_type") == "error" for o in c.get("outputs", []))]
    missing = [i for i,c in enumerate(cells, 1) if c["cell_type"]=="code" and source(c).strip() and c.get("execution_count") is None]
    text = "\n".join(source(c) for c in cells)
    print("Cells:", len(cells), "Nonempty code cells:", len(code))
    print("Error cells:", errors, "Unexecuted cells:", missing)
    print("Missing sections:", [s for s in ("5.8.", "6.1.", "6.6.", "6.7.", "6.8.") if s not in text])
    print("Last graph code present:", "leakage_experiment.png" in text)
    print("Last graph output present:", any("image/png" in o.get("data", {}) for c in code if "leakage_experiment.png" in source(c) for o in c.get("outputs", [])))
if __name__ == "__main__":
    disk = nb.read_bytes()
    print("SAVED NOTEBOOK")
    inspect(disk)
    commit = subprocess.check_output(["git","show","HEAD:"+nb.name])
    print("LATEST COMMIT")
    inspect(commit)
    print("Saved notebook matches HEAD:", disk == commit)
    for path in ("results/split_manifest.npz","results/mlp_error_features.csv","results/leakage_comparison.csv","figures/leakage_experiment.png","requirements.txt"):
        print(path, "OK" if Path(path).is_file() and Path(path).stat().st_size else "MISSING")
