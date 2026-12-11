#!/bin/bash
# render_all.sh W H NAME : renders in 4 parallel chunks then concatenates
W=$1; H=$2; N=$3; END=$(python3 -c "import json;print(json.load(open('out/timing.json'))['END'])"); K=4
cd "$(dirname "$0")"
for i in $(seq 0 $((K-1))); do
  s=$(python3 -c "print($END*$i/$K)"); e=$(python3 -c "print($END*($i+1)/$K)")
  node render.js $W $H $s $e out/${N}_part$i.mp4 > out/${N}_log$i.txt 2>&1 &
done
wait
rm -f out/${N}_list.txt; for i in $(seq 0 $((K-1))); do echo "file '${N}_part$i.mp4'" >> out/${N}_list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/${N}_list.txt -c copy out/${N}_video.mp4 && echo DONE $N
