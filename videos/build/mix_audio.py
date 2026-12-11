#!/usr/bin/env python3
# builds out/audio.m4a from out/timing.json (exported by index.html via timing.js):
# tightened voiceover (vo2/*.wav) placed on the timeline + soft ambience + gentle whooshes
import json,subprocess,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
T=json.load(open('out/timing.json'));END=T['END'];S=T['S']
pieces=[]  # (file, trim_start, trim_end, at)
for n in [1,2,3,4,5,6,8,9]: pieces.append((f'vo2/s{n}.wav',None,None,S[str(n)]))
pieces.append(('vo2/s0.wav',None,None,T['BIS']))  # Bismillah
pieces.append(('vo2/hook.wav',None,None,T['HS']))  # opening hook line
pieces.append(('vo2/guests.wav',None,None,T['GS']))  # guest names
pieces.append(('vo2/s7.wav',0,T['s7cut'],T['S7A']+0.2))
pieces.append(('vo2/s7.wav',T['s7cut'],None,T['S7B']))
args=[];fc='';labs=''
for i,(f,a,b,at) in enumerate(pieces):
  args+=['-i',f];tr=''
  if a is not None: tr=f"atrim=start={a}"+(f":end={b}" if b else '')+",asetpts=PTS-STARTPTS,"
  d=int(at*1000);fc+=f"[{i}:a]{tr}aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=9,adelay={d}|{d},apad=whole_dur={END}[v{i}];";labs+=f"[v{i}]"
fc+=f"{labs}amix=inputs={len(pieces)}:normalize=0[vo];"
fc+=f"anoisesrc=color=brown:amplitude=0.5:duration={END}:sample_rate=48000,lowpass=f=500,highpass=f=60,volume=0.035,afade=t=in:d=3,afade=t=out:st={END-4}:d=4[amb];"
wl=''
for k,w in enumerate(T['WH']):
  d=int(max(0,w)*1000)
  fc+=f"anoisesrc=color=pink:amplitude=0.6:duration=1.4:sample_rate=48000,bandpass=f=1200:width_type=o:w=2,afade=t=in:d=0.7:curve=qsin,afade=t=out:st=0.7:d=0.7:curve=qsin,volume=0.09,adelay={d}|{d},apad=whole_dur={END}[w{k}];";wl+=f"[w{k}]"
fc+=f"{wl}amix=inputs={len(T['WH'])}:normalize=0[wh];[vo][amb][wh]amix=inputs=3:normalize=0,alimiter=limit=0.89,aformat=channel_layouts=stereo[out]"
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fc,'-map','[out]','-t',str(END),'-c:a','aac','-b:a','192k','out/audio.m4a'],check=True)
print('AUDIO OK',END)
