import sys, json, numpy as np
sys.path.insert(0,'/home/hatch/workspace/projects/evolution-rsi/rsi_v2/code')
from common import V2
import os
from scipy.stats import spearmanr
RES=os.path.join(V2,'results')
z=np.load(os.path.join(RES,'prepared.npz')); d={k:z[k] for k in z.files}
diag=json.loads(str(d['diag_json']))
y=d['meta_y']; mu=d['mu_cf']; Z=d['Z128_meta'].astype(np.float32)
n=len(y); fold=np.arange(n)%5
def bin_cal(mu_tr,y_tr,mu_te):
    bins=np.quantile(mu_tr,np.linspace(0,1,41)); bins[0]=-99; bins[-1]=99
    cent=[];mean=[]
    for i in range(40):
        m=(mu_tr>=bins[i])&(mu_tr<bins[i+1]); cent.append(mu_tr[m].mean()); mean.append(y_tr[m].mean())
    return np.interp(mu_te,np.array(cent),np.array(mean))
def feats(Z_,mu_): return np.hstack([Z_,mu_[:,None]/10,np.abs(mu_-9.5)[:,None]/5]).astype(np.float32)
mu_cal=np.zeros(n); sig_raw=np.zeros(n)
for k in range(5):
    tr,te=fold!=k,fold==k
    mu_cal[te]=bin_cal(mu[tr],y[tr],mu[te])
    Xtr=feats(Z[tr],mu[tr]); tgt=np.log(np.abs(y[tr]-mu[tr])+0.1)
    w=np.linalg.solve(Xtr.T@Xtr+100*np.eye(Xtr.shape[1]),Xtr.T@(tgt-tgt.mean()))
    sig_raw[te]=np.exp(feats(Z[te],mu[te])@w+tgt.mean())
# scale sigma by NLL on meta
resid=y-mu_cal; best=None
for c in np.linspace(0.5,2.5,41):
    var=(c*sig_raw)**2; nll=0.5*np.mean(np.log(var)+resid**2/var)
    if best is None or nll<best[0]: best=(nll,c)
c=best[1]; sigma_meta=c*sig_raw
print('sigma scale',c,'sigma vs |resid| spearman',spearmanr(sigma_meta,np.abs(resid)).statistic,
      'mu_cal mae',np.abs(resid).mean(),'vs raw',np.abs(y-mu).mean())
# full-meta models for defined
mu_def_cal=bin_cal(mu,y,d['mu_def'])
X=feats(Z,mu); tgt=np.log(np.abs(y-mu)+0.1)
w=np.linalg.solve(X.T@X+100*np.eye(X.shape[1]),X.T@(tgt-tgt.mean()))
sigma_def=c*np.exp(feats(d['Z128_def'].astype(np.float32),d['mu_def'])@w+tgt.mean())
diag.update(sigma_model='residual_variance_ridge+nonlinear_bin_calibration',
            sigma_model_vs_abserr_spearman=float(spearmanr(sigma_meta,np.abs(resid)).statistic),
            mu_cal_mae=float(np.abs(resid).mean()), sigma_scale=float(c))
d['mu_cf']=mu_cal; d['mu_def']=mu_def_cal
d['sigma_model_meta']=sigma_meta; d['sigma_model_def']=sigma_def
d['diag_json']=np.array(json.dumps(diag))
np.savez_compressed(os.path.join(RES,'prepared.npz'),**d)
print('updated prepared',diag)
