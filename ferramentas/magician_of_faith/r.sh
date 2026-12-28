cd /root/w;~/venv/bin/python anim_fe.py out/fe $1 2>&1 | grep -E "^(Idle|Def|Att|Dam|Des|Sum)|Error|line |FIM"
