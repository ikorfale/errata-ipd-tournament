import pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
def test_readme_quotes_both_rules():
    out = subprocess.run([sys.executable, str(R / 'erratum/side_by_side.py')], capture_output=True, text=True, check=True).stdout.strip()
    assert out in (R / 'README.md').read_text()
    assert out == (R / 'erratum/side_by_side.txt').read_text().strip()
