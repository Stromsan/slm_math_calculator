import json, subprocess, sys

def run(args):
    r = subprocess.run([sys.executable, "demo_mathsigns.py"] + args, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()

# Test 1: Fläche → ×
rc, out, err = run(["-t", "fläche eines rechtecks berechnen"])
assert rc == 0, err
assert "×" in out, out
print("[OK] Fläche -> ×")

# Test 2: Grenzwert → lim (JSON)
rc, out, err = run(["--json", "-t", "grenzwert wenn x gegen 0 geht"])
assert rc == 0, err
data = json.loads(out)
assert any(item.get("symbol") == "lim" for item in data), out
print("[OK] Grenzwert -> lim")

print("✅ Alle Tests bestanden.")
