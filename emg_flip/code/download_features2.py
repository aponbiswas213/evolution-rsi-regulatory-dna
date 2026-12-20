import os, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
BASE="https://physionet-open.s3.amazonaws.com/grabmyo/1.1.0"
EMG=[i for i in range(32) if i not in (16,23,24,31)]
OUT=os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/data/features.npz")
def fetch(idx_task):
    idx,(s,p,g,t)=idx_task
    url=f"{BASE}/Session{s}/session{s}_participant{p}/session{s}_participant{p}_gesture{g}_trial{t}.dat"
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={'Range':'bytes=131072-524287'})
            with urllib.request.urlopen(req,timeout=60) as r: raw=r.read()
            if len(raw)!=393216: raise ValueError(len(raw))
            x=np.frombuffer(raw,dtype='<i2').reshape(-1,32)[:,EMG].astype(np.float32)
            x=x.reshape(12,512,28)
            feat=np.log1p(np.concatenate([np.abs(x).mean(1),np.sqrt((x*x).mean(1)),np.abs(np.diff(x,axis=1)).sum(1)/512],axis=1))
            return idx,feat,None
        except Exception as e:
            err=str(e)
    return idx,None,err
tasks=[(s,p,g,t) for p in range(1,17) for s in (1,2,3) for g in range(1,18) for t in range(1,8)]
X=np.zeros((len(tasks),12,84),dtype=np.float32); meta=np.array(tasks); fails=[]; done=0
with ThreadPoolExecutor(max_workers=32) as ex:
    futs=[ex.submit(fetch,(i,t)) for i,t in enumerate(tasks)]
    for f in as_completed(futs):
        idx,feat,err=f.result(); done+=1
        if feat is None: fails.append((tasks[idx],err))
        else: X[idx]=feat
        if done%500==0:
            print(done,"fails",len(fails),flush=True)
            np.savez_compressed(OUT,X=X,meta=meta)
np.savez_compressed(OUT,X=X,meta=meta)
print("done",done,"fails",len(fails),fails[:5],flush=True)
