"""Offline v2 continuity. Old readers must reject the new Git package format."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

api = runpy.run_path(str(Path(__file__).with_name("test-checker.py")))
run, sha, skills = api["run"], api["sha"], api["SKILLS"]


def fingerprint(directory):
    return {str(p.relative_to(directory)): sha(p) for p in directory.rglob("*") if p.is_file()}


def switch(fixture, installed, projection, base, first):
    root = fixture.parent
    spec = fixture / "docs/maxi/specs/0001-upgrade"
    tasks = spec / "tasks.md"
    workspace = fixture / ".superpowers/sdd" / Path(projection).stem
    ledger = workspace / "progress.md"
    kept = [spec/"reviews/design-review.md", spec/"analysis.md", Path(projection),
            workspace/"review-task-1.diff"]
    kept.append(fixture/"core.py")
    original = list(map(sha, kept))
    run(sys.executable, "-B", "-c", "from core import count_nonempty as count; "
        "assert count(' ') == 0 and count('a\\n \\nb') == 2", cwd=fixture)
    paused = ledger.read_bytes()
    assert tasks.read_text().count("[x]") == 1 and "[x] T001" in tasks.read_text()
    assert paused.count(b"Task 1: complete") == 1 and b"Task 2: complete" not in paused
    assert run("git", "rev-parse", "HEAD", cwd=fixture) == first
    shutil.copytree(fixture, root/"pristine")

    def install(source, version):
        shutil.rmtree(installed)
        shutil.copytree(source, installed)
        assert fingerprint(source) == fingerprint(installed)
        manifest = source.parent/".codex-plugin/plugin.json"
        shutil.copyfile(manifest, root/"installed-plugin.json")
        assert json.loads((root/"installed-plugin.json").read_text())["version"] == version
        print(version, sha(installed/"subagent-driven-development/scripts/review-package"))
        assert list(map(sha, kept)) == original

    def verify():
        assert run("bash", installed/"analyze/readiness-contract.sh", "verify", spec/"analysis.md",
                   spec/"spec.md", spec/"plan.md", tasks, fixture) == "READINESS_VERIFIED"
        assert run("bash", installed/"x-develop/project-tasks.sh", "--spec", spec/"spec.md",
                   "--plan", spec/"plan.md", "--tasks", tasks, "--output",
                   fixture/".superpowers/sdd/projections/requested.md", "--state-file",
                   fixture/".superpowers/sdd/active-0001-upgrade", "--verify-only", cwd=fixture) == projection

    def finish():
        verify()
        assert ledger.read_bytes() == paused and run("git", "rev-parse", "HEAD", cwd=fixture) == first
        head, _, _, _, _, receipt, _ = api["finish_counter"](fixture, installed, projection, base, first)
        assert run("git", "rev-parse", "HEAD^", cwd=fixture) == first
        assert run("git", "rev-parse", "HEAD", cwd=fixture) == head
        assert ledger.read_bytes().startswith(paused) and tasks.read_text().count("[x]") == 2
        for n in (1, 2):
            assert ledger.read_text().count(f"Task {n}: complete") == 1
        assert list(map(sha, kept)) == original
        assert (workspace/"maxi-final-review.md").read_text().count("**Ready to merge?**") == 1
        sample = root/"sample.txt"
        sample.write_text("é\n \n\t\nnext\n", encoding="utf-8")
        cli = [sys.executable, "-B", fixture/"line_counter.py"]
        assert subprocess.check_output([*cli, sample]) == b"2\n"
        bad = subprocess.run([*cli, root/"absent"], capture_output=True)
        assert bad.returncode != 0 and bad.stderr == b"Unreadable file\n" and not bad.stdout
        return receipt

    assert json.loads((root/"installed-plugin.json").read_text())["version"] == "2.10.0"
    assert fingerprint(installed) == fingerprint(old)
    assert sha(installed/"subagent-driven-development/scripts/review-package") == sha(old/"subagent-driven-development/scripts/review-package")
    install(skills, "2.11.0")
    guard = (installed/"subagent-driven-development/references/branch-guard.md").read_text()
    assert "git branch --show-current" in guard and "git switch -c" in guard
    assert "branch-guard.md" in (installed/"implement/SKILL.md").read_text()
    assert run("git", "branch", "--show-current", cwd=fixture) == "main"
    run("git", "switch", "-qc", Path(projection).stem, cwd=fixture)
    assert run("git", "branch", "--show-current", cwd=fixture) == Path(projection).stem
    verify()
    for data in (None, b"wrong projection"):
        if data is None:
            Path(projection).unlink()
        else:
            Path(projection).write_bytes(data)
        assert (workspace/"task-1-brief.md").exists()
        try:
            verify()
        except subprocess.CalledProcessError as error:
            assert "project-tasks.sh" in str(error.cmd)
        else:
            raise AssertionError("cached brief bypassed projection")
        shutil.copyfile(root/"pristine"/Path(projection).relative_to(fixture), projection)
    receipt = finish()
    before = fingerprint(fixture)
    install(old, "2.10.0")
    proc = subprocess.run(["bash", installed/"x-develop/result-contract.sh", "--tasks", tasks,
                           "--receipt", receipt], cwd=fixture, capture_output=True, text=True)
    assert proc.returncode and "READY_TO_FINISH" not in proc.stdout
    assert "full review package bytes" in proc.stderr, proc.stderr
    assert before == fingerprint(fixture)
    print("Incompatible terminal package. Restore 2.11 to validate this receipt.")
    shutil.rmtree(fixture)
    shutil.copytree(root/"pristine", fixture)
    assert fingerprint(fixture) == fingerprint(root/"pristine")
    finish()
    print("Pristine rollback passed")


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    old = root/"old/skills"
    old.parent.mkdir()
    # Pin the complete source tree across commit identity rewrites.
    ref = run("git", "rev-parse", "v2.10.0^{commit}")
    if run("git", "rev-parse", ref + "^{tree}") != "5d260eb2a62b57022a6408468c03b4322f246d1c":
        raise ValueError("Unexpected v2.10.0 source tree")
    archive = subprocess.check_output(["git", "archive", ref, "skills", ".codex-plugin/plugin.json"])
    subprocess.run(["tar", "-xf", "-", "-C", old.parent], input=archive, check=True)
    assert sha(old/"subagent-driven-development/scripts/review-package") != sha(skills/"subagent-driven-development/scripts/review-package")
    api["make_complete"](root, old, switch)
