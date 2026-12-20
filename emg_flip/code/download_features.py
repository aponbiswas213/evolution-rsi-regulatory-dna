import os, io, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
BASE="https://physionet.org/files/grabmyo/1.1.0"
# EMG channel indices: F1-16 (0-15), U1(16), W1-6(17-22), U2(23),U3(24), W7-12(25-30), U4(31)
EMG=[i for i in range(32) if i not in (16,23,24,31)]
def fetch(task):
    s,p,g,t=task
    url=f"{BASE}/Session{s}/session{s}_participant{p}/session{s}_participant{p}_gesture{g}_trial{t}.dat"
    try:
        with urllib.request.urlopen(url,timeout=60) as r: raw=r.read()
    except Exception as e:
        return task,None,str(e)
    x=np.frombuffer(raw,dtype='<i2').reshape(-1,32)[:,EMG].astype(np.float32)
    # middle 1-4s: samples 2048:8192, 12 windows of 512
    x=x[2048:8192].reshape(12,512,28)
    mav=np.abs(x).mean(1); rms=np.sqrt((x*x).mean(1)); wl=np.abs(np.diff(x,axis=1)).sum(1)/512
    feat=np.log1p(np.concatenate([mav,rms,wl],axis=1))  # 12 x 84
    return task,feat,None
tasks=[(s,p,g,t) for p in range(1,17) for s in (1,2,3) for g in range(1,18) for t in range(1,8)]
print("tasks",len(tasks),flush=True)
X=np.zeros((len(tasks),12,84),dtype=np.float32); meta=np.array(tasks); fails=[]
with ThreadPoolExecutor(max_workers=48) as ex:
    for i,(task,feat,err) in enumerate(ex.map(fetch,tasks)):
        if feat is None: fails.append((task,err))
        else: X[i]=feat
        if i%1000==0: print(i,"fails",len(fails),flush=True)
np.savez_compressed(os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/data/features.npz"),X=X,meta=meta)
print("done fails",len(fails),fails[:5])
