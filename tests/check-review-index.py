"""Frozen decision cases. Only the owner/index and freshness are machine-judged."""
from pathlib import Path
import tempfile
import json
import subprocess

review = Path(__file__).resolve().parents[1]/"skills/review"
# Expected phase, verdict and publication are fixed independently of the index.
cases = [
    ("unlinked", "readiness", "critical", "no pass"),
    ("linked", "design", "conflict", "rejection only"),
    ("stale", "owner", "superseded link", "preserve report"),
    ("cycle", "readiness", "cycle", "no pass"),
    ("history", "design and readiness", "conforming successor", "approve and pass"),
]
for case, phase, finding, publication in cases:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        maxi = root/"docs/maxi"
        directory = maxi/"specs/0001-case"
        directory.mkdir(parents=True)
        adr = maxi/"adr"
        adr.mkdir()
        (maxi/"constitution.md").write_text("MUST keep records private.\n")
        old, new = adr/"0001-old.md", adr/"0002-current.md"
        old.write_text("---\nstatus: superseded\nsuperseded_by: 0002\n---\nPublish records.\n")
        new.write_text("---\nstatus: " + ("superseded\nsuperseded_by: 0001" if case == "cycle"
                       else "accepted\nsupersedes: 0001") + "\n---\n" +
                       ("Publish records." if case == "unlinked" else "Keep records private."))
        spec, plan = directory/"spec.md", directory/"plan.md"
        link = {"linked": new.stem, "history": new.stem, "stale": old.stem}.get(case, "")
        spec.write_text(f"---\nrelated_adrs: [{link}]\n---\n")
        plan.write_text("Publish records." if case == "linked" else "Keep records private.")
        args = ["bash", review/"review-inputs.sh", "index", root, spec, plan]
        result = subprocess.run(args, capture_output=True)
        if case == "stale":
            assert result.returncode == 2
            continue
        rows = json.loads(result.stdout)
        assert [r["path"] for r in rows] == sorted(str(p.relative_to(root)) for p in maxi.rglob("*.md"))
        assert rows[0]["superseded_by"] == "0002" and not rows[0]["applicable"]
        assert rows[1]["applicable"] == bool(link)
        if case == "cycle":
            assert rows[1]["superseded_by"] == "0001"
        assert len(rows) == 5
print("Decision coverage verified for five fixtures. Semantic verdicts require independent review.")

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    directory = root/"docs/maxi/specs/0001-example"
    directory.mkdir(parents=True)
    (root/"docs/maxi/constitution.md").write_text("Rules\n")
    adr = root/"docs/maxi/adr"
    adr.mkdir()
    (adr/"0001-old.md").write_text('---\n"status": superseded\nsuperseded_by: 0002\n---\n')
    (adr/"0002-new.md").write_text("---\nstatus: accepted\nsupersedes: 0001\n---\n")
    spec, plan = directory/"spec.md", directory/"plan.md"
    plan.write_text("Plan\n")
    args = ["bash", review/"review-inputs.sh", "index", root, spec, plan]
    for header in ['related_adrs:\n  - 0002-new', '"related_adrs": ["0002-new"]', "'related_adrs':\n- '0002-new' # ok"]:
        spec.write_text(f"---\n{header}\n---\n")
        rows = json.loads(subprocess.check_output(args))
        assert rows[1]["applicable"] and rows[1]["supersedes"] == "0001"
    for header in ['"related_adrs": [0001-old]', 'related_adrs: []\n"related_adrs": []',
                   'related_adrs: [0002-new, 0002-new]', 'related_adrs: [', 'related_adrs: 0002-new']:
        spec.write_text(f"---\n{header}\n---\n")
        assert subprocess.run(args, capture_output=True).returncode == 2
