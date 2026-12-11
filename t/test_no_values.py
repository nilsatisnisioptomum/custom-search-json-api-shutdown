import os, subprocess, sys, tempfile
d = tempfile.mkdtemp()
secret = "AIzaSyFAKE_SECRET_VALUE_1234567890abc"
cx = "0123456789abcdef:zzzcxvalue"
open(os.path.join(d, ".env"), "w").write(f"GOOGLE_CSE_ID={cx}\nGOOGLE_CSE_KEY={secret}\n")
open(os.path.join(d, "a.py"), "w").write(f'url="https://www.googleapis.com/customsearch/v1?key={secret}&cx={cx}"\n')
out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "..", "find_cse_calls.py"), d], capture_output=True, text=True).stdout
assert secret not in out and cx not in out and "zzzcxvalue" not in out, out
assert "GOOGLE_CSE_KEY" in out and ".env:2" in out and "a.py:1" in out, out
print("PASS: scanner printed locations and variable names only, no values\n" + out)
