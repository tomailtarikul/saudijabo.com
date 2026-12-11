#!/bin/bash
# builds out/audio.m4a : voiceover placed on the timeline + soft ambience + gentle title whooshes
cd "$(dirname "$0")"
END=256
STARTS=(7.0 25.5 54.5 86.5 124.5 150.3 181.0 209.0 248.2)
WH=(0.6 19.8 160.0 162.3 230.8 239.2)
in=(); fc=""; n=0
for i in $(seq 1 9); do in+=(-i vo/s$i.mp3); d=$(python3 -c "print(int(${STARTS[$((i-1))]}*1000))")
  fc+="[$n:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=9,adelay=${d}|${d},apad=whole_dur=${END}[v$n];"; n=$((n+1)); done
vo=""; for i in $(seq 0 8); do vo+="[v$i]"; done
fc+="${vo}amix=inputs=9:normalize=0[vo];"
# ambience: very soft brown noise, low-passed (wind/room tone)
fc+="anoisesrc=color=brown:amplitude=0.5:duration=${END}:sample_rate=48000,lowpass=f=500,highpass=f=60,volume=0.035,afade=t=in:d=3,afade=t=out:st=$((END-4)):d=4[amb];"
k=0; wl=""
for w in "${WH[@]}"; do d=$(python3 -c "print(int($w*1000))")
  fc+="anoisesrc=color=pink:amplitude=0.6:duration=1.4:sample_rate=48000,bandpass=f=1200:width_type=o:w=2,afade=t=in:d=0.7:curve=qsin,afade=t=out:st=0.7:d=0.7:curve=qsin,volume=0.10,adelay=${d}|${d},apad=whole_dur=${END}[w$k];"; wl+="[w$k]"; k=$((k+1)); done
fc+="${wl}amix=inputs=$k:normalize=0[wh];"
fc+="[vo][amb][wh]amix=inputs=3:normalize=0,alimiter=limit=0.89,aformat=channel_layouts=stereo[out]"
ffmpeg -v error -y "${in[@]}" -filter_complex "$fc" -map "[out]" -t $END -c:a aac -b:a 192k out/audio.m4a && echo AUDIO OK
