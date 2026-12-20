. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'E1 va E2'
Show '.\.venv\Scripts\python.exe scripts\lab1_e1_parallel.py "local[1]"'
& $PY scripts\lab1_e1_parallel.py "local[1]" | Tee-Object -FilePath logs\e1_local1.txt
Show '.\.venv\Scripts\python.exe scripts\lab1_e1_parallel.py "local[2]"'
& $PY scripts\lab1_e1_parallel.py "local[2]" | Tee-Object -FilePath logs\e1_local2.txt
Show '.\.venv\Scripts\python.exe scripts\lab1_e2_query.py'
& $PY scripts\lab1_e2_query.py | Tee-Object -FilePath logs\e2.txt
Show '# Kiem chung doc lap bang pandas (gio 8 va 17)'
& $PY -c "import pandas as pd; d=pd.read_csv('data/raw/hour.csv'); w=d[d.workingday==1]; [print(f'hr={h}: n={len(w[w.hr==h])}, sum={w[w.hr==h].cnt.sum()}, avg={w[w.hr==h].cnt.mean():.4f}') for h in (8,17)]" | Tee-Object -FilePath logs\e2_verify.txt
Copy-Item reports\lab1_e1_*.json reports\lab1\ -Force
Copy-Item reports\lab1_e2_*.json reports\lab1\ -Force
Done 'e1_e2'
