# Shortens long pauses inside each voiceover file (vo/<name>.mp3 -> vo2/<name>.wav)
# long pauses inside each voiceover file; writes vo2/sN.wav and vo2/map.json
# map.json: per scene, list of [orig_time, new_time] breakpoints (piecewise linear) and new duration
import subprocess,re,json,os,sys
KEEP=0.28           # pause length kept after compression (s)
os.makedirs('vo2',exist_ok=True); out={}
NAMES=[f's{i}' for i in range(1,10)]+['hook','guests']
for name in NAMES:
    i=name[1:] if re.fullmatch(r's\d',name) else name
    src=f'vo/{name}.mp3'
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    log=subprocess.run(['ffmpeg','-i',src,'-af','silencedetect=n=-40dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
    sil=list(zip(st,en+[dur]*(len(st)-len(en))))
    keep=[];t=0.0
    for s,e in sil:
        if s<0.05: t=max(0,e-0.05); continue           # leading silence
        if e>=dur-0.02: keep.append((t,min(dur,s+0.15))); t=None; break   # trailing silence
        keep.append((t,s+KEEP/2)); t=e-KEEP/2
    if t is not None: keep.append((t,dur))
    # breakpoints
    bp=[];nt=0.0
    for a,b in keep: bp.append([a,nt]); nt+=b-a; bp.append([b,nt])
    flt=''.join(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0,b-a-0.03):.3f}:d=0.03[p{k}];' for k,(a,b) in enumerate(keep))
    flt+=''.join(f'[p{k}]' for k in range(len(keep)))+f'concat=n={len(keep)}:v=0:a=1[o]'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-filter_complex',flt,'-map','[o]','-ar','48000',f'vo2/{name}.wav'],check=True)
    out[i]={'bp':bp,'dur':nt,'orig':dur}
    print(i,f'{dur:.2f} -> {nt:.2f}')
json.dump(out,open('vo2/map.json','w'))
open('vo2/map.js','w').write('window.VOMAP='+json.dumps(out)+';')
