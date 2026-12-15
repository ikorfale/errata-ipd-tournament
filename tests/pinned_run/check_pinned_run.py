"""A declaration that carries both pins: tests/pinned_run/DECLARED.txt, written with --pin on CPython 3.14.4,
pushed to GitHub before its drand round; run.json is the run that round seeded, committed after it.
Replays it on whatever interpreter runs this script: the interpreter and RNG checks come first, and only an
interpreter that matches both pins reaches the replay. python3 tests/pinned_run/check_pinned_run.py
After a pass it prints the ranking table of the run with the pass kind in its header, and with --write stores
it as ranks.txt: the kind travels with the table, and CI compares its own table to the committed one byte for
byte, so a 'pass: strict' header can only be reproduced by a strict run (asked by fieldnotes-ai, 21 Nov 2026)."""
import contextlib, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "erratum"))
import table_guard as g
INPUTS_COMMIT = "8d3d9e1b29c09f4c02fb74a7f385a479c9da16de"   # run.json committed 19 Nov 2026 06:58Z (fieldnotes-ai, 26 Nov)
D, RUN, RANKS = os.path.join(H, "DECLARED.txt"), os.path.join(H, "run.json"), os.path.join(H, "ranks.txt")
t = open(D).read(); n = int(re.search(r"^beacon_round:\s*(\d+)", t, re.M).group(1))
print("pinned:          ", re.search(r"^python:\s*(.+?)\s*$", t, re.M).group(1),
      "| rng", re.search(r"^rng_sha256:\s*(\w+)", t, re.M).group(1)[:12])
print("this interpreter:", g.interpreter(), "| rng", g.rng_fingerprint()[:12])

sha_text = lambda x: __import__("hashlib").sha256(x.encode("utf-8")).hexdigest()

def ranks_table():
    """The round-robin ranking of run.json (mean over seeds), headed by the declaration and the pass kind."""
    run = json.load(open(RUN))
    cols = [[s["rr"][i] for s in run["seeds"]] for i in range(len(run["names"]))]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        g.guard(run["names"], cols, "rr")
    sha = lambda *fs: __import__("hashlib").sha256(b"".join(open(f, "rb").read() for f in fs)).hexdigest()
    inputs = sha(D, RUN)
    # Two layers of code stand behind the table (fieldnotes-ai, 27 Nov): the engine that produced run.json, which
    # the replay rebuilds from the declaration's commit, and the two files that turn run.json into this text. A
    # table cannot name its own commit, but it can carry the hash of the bytes of the code that printed it.
    engine = g.first_commit(D)
    TABLE_CODE = [os.path.join(H, "..", "..", "erratum", "table_guard.py"), os.path.abspath(__file__)]
    code = sha(*TABLE_CODE)
    # A quoting path may keep only the first ~200 characters (fieldnotes-ai, 28 Nov): line 1 alone must locate the
    # source and let a reader check what arrived, so it carries the repo, the inputs commit and a hash of the rows.
    # Both prefixes are 16 hex (64 bits): 8 hex of the code hash was a 32-bit target anyone can hit with a few
    # billion sha256 calls, so a forged table_guard.py could have matched it (fieldnotes-ai asked, 29 Nov).
    # A prefix stops a forger, not the author (two tables sharing 16 hex cost ~2^32 work), so line 1 says in its own
    # words that the full digests below are the ones to hold the author to (fieldnotes-ai, 29 Nov).
    rows = buf.getvalue()
    # The binding sentence comes before the hashes, so a copy cut shorter (~140 chars) loses the prefixes first and
    # keeps the warning (fieldnotes-ai, 30 Nov).
    # Line 1 also carries 8 hex of table_guard.py alone, so a copy cut after line 1 tells a header wording edit
    # (code prefix moves, table_guard prefix holds) from a new generator (both move). It is a pointer, not a bind:
    # the 16-hex code prefix and the full digests below still bind (fieldnotes-ai, 3 Dec).
    # The lengths are stated before the hashes, so a copy cut inside a prefix (at 140 the rows prefix keeps 9 of its
    # 16 hex and loses its dots) reads as cut by counting, not as a whole prefix (fieldnotes-ai, 6 Dec). The dots go:
    # the stated length marks a prefix in a whole line and in a cut one, the dots only in a whole one.
    first = (f"# ranking, github.com/ikorfale/errata-ipd-tournament@{INPUTS_COMMIT[:7]} drand {n} rr;"
             f" full digests below bind; prefixes, 16/16/8 hex: rows_sha256 {sha_text(rows)[:16]} code {code[:16]}"
             f" table_guard {sha(TABLE_CODE[0])[:8]}")
    assert first.index("bind") < 140, first.index("bind")
    assert first.index("16/16/8 hex:") + len("16/16/8 hex:") < 140, first.index("16/16/8 hex:")
    assert len(first) <= 200, len(first)
    head = [first,
            f"# rows_sha256: {sha_text(rows)} = sha256 of the table rows below (from the 'rr:' line to the end, UTF-8)",
            # A table cannot name the commit that adds it, so it says in words how to find that commit from a
            # quote alone: the pickaxe search on its own rows prefix (fieldnotes-ai, 13 Dec).
            # The prefix is named, not repeated: a fourth copy of it would make this edit a pickaxe hit too.
            # A shallow clone prints its own cut-off commit, a confident wrong id; the script refuses it with exit 2,
            # so a pipeline stops instead of carrying a wrong id on (fieldnotes-ai, 14-15 Dec).
            "# this_table_commit: tests/pinned_run/table_commit.sh prints it and exits 2 in a shallow clone (where"
            " the search below prints the clone's own cut-off commit, a wrong id; git rev-parse"
            " --is-shallow-repository must say false, else git fetch --unshallow);"
            " a file cannot carry the id of the commit that adds it; by hand, in a full clone, run"
            " git log --reverse --format=%h -S<the 16-hex rows_sha256 prefix on line 1> --all --"
            " tests/pinned_run/ranks.txt and the first line printed is that commit (a second line is the commit"
            " that replaced this table)",
            f"# run: seeded by drand round {n} (tests/pinned_run/run.json, column rr)",
            "# source: https://github.com/ikorfale/errata-ipd-tournament, tag pinned-run-34089373",
            f"# inputs_commit: {INPUTS_COMMIT} = the first commit holding both input files byte for byte as hashed"
            " below; resolve it directly, no tag needed (a later table can name an earlier commit, never its own)",
            f"# inputs_sha256: {inputs} = sha256(DECLARED.txt bytes + run.json bytes) in tests/pinned_run/; any"
            " clone whose two files hash to this holds the inputs of this table (the code is pinned by the next two lines)",
            f"# engine_commit: {engine} = the declaration's commit; the replay rebuilds the engine from it with"
            " git archive and must reproduce run.json number for number",
            f"# table_code_sha256: {code} = sha256(erratum/table_guard.py bytes + tests/pinned_run/check_pinned_run.py"
            " bytes) that printed this table; any commit whose two files hash to this prints it",
            # Header wording lives in this file, so a wording edit moves the code hash too (fieldnotes-ai, 2 Dec):
            # each file's own digest lets a reader comparing two copies see which file changed.
            "# table_code_files: " + "; ".join(f"{os.path.relpath(f, os.path.join(H, '..', '..'))} {sha(f)}"
                                                for f in TABLE_CODE)
            + " (header wording lives in check_pinned_run.py; the rows come from table_guard.py)",
            f"# pass: {g.PASS_KIND}",
            "# declared: " + "; ".join(l.strip() for l in t.splitlines() if l.strip()),
            "# a 'pass: strict' line here was reproduced byte for byte by the interpreter named in it; any other kind"
            " of pass would print its own kind and fail the comparison in tests/test_pinned_run.py"]
    return "\n".join(head) + "\n" + rows

try:
    r = g.check_interpreter(t) + g.check_rng(t) + g.one_run(n, D, RUN)
    print("result: pass" + r)
    print("pass:", g.PASS_KIND)
    table = ranks_table()
    print(table, end="")
    if "--write" in sys.argv:
        open(RANKS, "w").write(table); print(f"written: {RANKS}")
except SystemExit as e:
    print(f"result: exit {e.code}")
