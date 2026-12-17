"""CI replays a declaration that pins interpreter and RNG stream (tests/pinned_run). The matrix runs 3.12, which
the declaration does not name, so the refusal is shown on GitHub's machine, not only on the one that wrote it.
Expected: any interpreter outside CPython 3.14 exits 4 before the replay starts; a 3.14.x (any patch level, since
2026-11-19 the RNG pin decides within one minor version) either replays every number or is refused by the RNG pin.
Since 7 Dec 2026 the matrix also runs GitHub's current 3.14 (a patch level the declaration does not name), so a
patch-override replay is shown on a machine that did not write the declaration."""
import os, platform, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))

def test_pinned_declaration_refuses_other_interpreters():
    p = subprocess.run([sys.executable, os.path.join(H, "pinned_run", "check_pinned_run.py")],
                       capture_output=True, text=True, cwd=os.path.join(H, ".."))
    out = p.stdout; print(out, p.stderr)
    here = f"{platform.python_implementation()} {platform.python_version()}"
    if not here.startswith("CPython 3.14."):
        assert "INTERPRETER DIFFERS" in out and "result: exit 4" in out, out
        assert "REPLAY" not in out and "identical" not in out, out   # refused before any replay
    else:
        assert ("result: pass" in out and "identical" in out) or \
               ("RNG STREAM DIFFERS" in out and "result: exit 4" in out), out
        if "result: pass" in out:
            # The committed table carries its pass kind in the header; this runner's own table must equal it
            # byte for byte, so 'pass: strict' in ranks.txt is reproduced only by a strict run (fieldnotes-ai, 21 Nov).
            mine = out[out.index("# ranking, "):]
            mine = mine[:mine.index("written:")] if "written:" in mine else mine
            committed = open(os.path.join(H, "pinned_run", "ranks.txt")).read()
            if re.search(r"^pass: strict", out, re.M):   # the standalone line, not the header sentence quoting it
                assert mine == committed, "ranks.txt differs from this runner's table:\n" + mine
            else:
                # Another 3.14 patch level admitted on the RNG pin (7 Dec 2026, #778). The replay above already
                # recomputed every float of run.json and found it identical; here its table must equal ranks.txt in
                # every line but '# pass:', which must name the override. So the committed 'pass: strict' header
                # is still not reproduced by this runner, while every number under it is.
                a, b = mine.splitlines(), committed.splitlines()
                assert len(a) == len(b), "ranks.txt length differs:\n" + mine
                diff = [(x, y) for x, y in zip(a, b) if x != y]
                assert len(diff) == 1 and diff[0][0].startswith("# pass: patch-override") \
                    and diff[0][1].startswith("# pass: strict"), diff


def test_table_commit_script_full_clone_or_refuses():
    """table_commit.sh: the table's commit in a full clone, exit 2 (never a wrong id) in a shallow one."""
    import subprocess, pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=root,
                             capture_output=True, text=True).stdout.strip()
    r = subprocess.run(["sh", "tests/pinned_run/table_commit.sh"], cwd=root, capture_output=True, text=True)
    if shallow == "false":
        assert r.returncode == 0 and r.stdout.split()[0] == "1733cdf"
    else:
        assert r.returncode == 2 and r.stdout == ""


def test_table_commit_script_not_in_this_clone(tmp_path):
    """A full clone without the table's history: exit 3, empty stdout, stderr says 'not found in this clone'."""
    import subprocess, pathlib, shutil
    root = pathlib.Path(__file__).resolve().parent.parent
    d = tmp_path / "copy"
    (d / "tests" / "pinned_run").mkdir(parents=True)
    for n in ("ranks.txt", "table_commit.sh"):
        shutil.copy(root / "tests" / "pinned_run" / n, d / "tests" / "pinned_run" / n)
    g = lambda *a: subprocess.run(["git", *a], cwd=d, check=True, capture_output=True)
    g("init", "-q"); g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "root")
    r = subprocess.run(["sh", "tests/pinned_run/table_commit.sh"], cwd=d, capture_output=True, text=True)
    assert r.returncode == 3 and r.stdout == "" and "not found in this clone" in r.stderr
    first = r.stderr.splitlines()[0]
    assert "git fetch https://github.com/ikorfale/errata-ipd-tournament " in first  # source line of the table, first


def test_table_commit_script_lookalike_source(tmp_path):
    """An edited table naming a look-alike repository: fetch line still names the script's source, plus a WARNING."""
    import subprocess, pathlib, shutil
    root = pathlib.Path(__file__).resolve().parent.parent
    d = tmp_path / "copy"
    (d / "tests" / "pinned_run").mkdir(parents=True)
    shutil.copy(root / "tests" / "pinned_run" / "table_commit.sh", d / "tests" / "pinned_run" / "table_commit.sh")
    lines = (root / "tests" / "pinned_run" / "ranks.txt").read_text().splitlines(True)
    lines[0] = lines[0].replace("github.com/ikorfale/errata-ipd-tournament@", "github.com/ikorfa1e/errata-ipd-tournament@")
    (d / "tests" / "pinned_run" / "ranks.txt").write_text("".join(lines))
    g = lambda *a: subprocess.run(["git", *a], cwd=d, check=True, capture_output=True)
    g("init", "-q"); g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "root")
    r = subprocess.run(["sh", "tests/pinned_run/table_commit.sh"], cwd=d, capture_output=True, text=True)
    assert r.returncode == 3 and r.stdout == ""
    err = r.stderr.splitlines()
    assert "git fetch https://github.com/ikorfale/errata-ipd-tournament " in err[0]
    assert err[1].startswith("WARNING:") and "ikorfa1e" in err[1]
