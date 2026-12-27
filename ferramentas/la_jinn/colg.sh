# mede cruzamentos do La Jinn: sh colg.sh arquivo.blend (um processo por clipe)
G='{"torso":["Hips","Spine","Chest"],"cabeca":["Head","Jaw"],"bracoL":["Forearm.L","Hand.L"],"bracoR":["Forearm.R","Hand.R"],"cauda":["Tail01","Tail02","Tail03","Tail04","Tail05","Tail06","Tail07","Tail08","Tail09","Tail10"],"bigL":["Beard2.L","Beard3.L"],"bigR":["Beard2.R","Beard3.R"]}'
P='[["bracoL","torso"],["bracoR","torso"],["bracoL","cauda"],["bracoR","cauda"],["bracoL","bracoR"],["bracoL","cabeca"],["bracoR","cabeca"],["bigL","torso"],["bigR","torso"],["bigL","bracoL"],["bigR","bracoR"],["cabeca","torso"]]'
Y=${PY:-python}
for c in ${2:-Idle Defense_Idle Attack Damage Defense Destroy Summon};do $Y col.py $1 La_Jinn "$G" "$P" $c 2>/dev/null | grep COL & done;wait
