from pathlib import Path
import subprocess, sys
root=Path(__file__).resolve().parent
passed=0
for n in range(1,41):
    p=root/'labs'/f'ch{n:02}.py'
    r=subprocess.run([sys.executable,str(p)],cwd=root,capture_output=True,text=True,timeout=30)
    print(f'CH{n:02} {"PASS" if r.returncode==0 else "FAIL"}\n{r.stdout}{r.stderr}'.rstrip())
    passed += r.returncode==0
print(f'Passed {passed}/40')
sys.exit(passed!=40)
