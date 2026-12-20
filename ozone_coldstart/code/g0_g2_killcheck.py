import zipfile, hashlib, json, itertools, math
from pathlib import Path
import numpy as np, pandas as pd
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'; RES=ROOT/'results'; RES.mkdir(exist_ok=True)
years=list(range(2018,2025)); out={'years':years,'files':{}}
frames=[]
for y in years:
    p=DATA/f'daily_44201_{y}.zip'; h=hashlib.sha256(p.read_bytes()).hexdigest()
    out['files'][str(y)]={'sha256':h,'bytes':p.stat().st_size}
    with zipfile.ZipFile(p) as z:
        name=z.namelist()[0]
        df=pd.read_csv(z.open(name),usecols=['State Code','County Code','Site Num','POC','Sample Duration','Pollutant Standard','Date Local','Units of Measure','Event Type','1st Max Value','State Name'],dtype={'State Code':str,'County Code':str,'Site Num':str})
    out['files'][str(y)]['rows_raw']=len(df)
    frames.append(df)
df=pd.concat(frames,ignore_index=True)
out['raw_rows']=len(df)
out['sample_durations']=df['Sample Duration'].value_counts().to_dict()
out['pollutant_standards']=df['Pollutant Standard'].astype(str).value_counts().to_dict()
out['event_types']=df['Event Type'].astype(str).value_counts().to_dict()
out['units']=df['Units of Measure'].value_counts().to_dict()
# prereg target row
d=df[(df['Sample Duration']=='8-HR RUN AVG BEGIN HOUR')].copy()
if (d['Pollutant Standard']=='Ozone 8-hour 2015').any(): d=d[d['Pollutant Standard']=='Ozone 8-hour 2015']
d=d[d['Units of Measure']=='Parts per million']
# Event: prefer Events Included / None standard; exclude Events Excluded if alternatives? prereg: contain Events Included or standard row.
# Keep None and Events Included; drop Excluded (would duplicate)
d=d[d['Event Type'].isin([float('nan'),'Included']) | d['Event Type'].isna()]
d['date']=pd.to_datetime(d['Date Local'],errors='coerce')
out['date_parse_failures']=int(d['date'].isna().sum()); d=d.dropna(subset=['date'])
d['monitor']=d['State Code']+'-'+d['County Code']+'-'+d['Site Num']+'-'+d['POC'].astype(str)
d['ppb']=d['1st Max Value']*1000
neg=(d['ppb']<0); out['negative_frac']=float(neg.mean()); d=d[~neg]
# dedup POC1 then median: monitor already includes POC; duplicates monitor-day median
before=len(d); d=d.groupby(['State Name','monitor','date'],as_index=False)['ppb'].median()
out['dedup_removed']=int(before-len(d)); out['rows_target']=len(d)
out['target_median_ppb']=float(d.ppb.median()); out['target_p99_ppb']=float(d.ppb.quantile(.99))
# monitor filter
mon=d.groupby(['State Name','monitor']).agg(n=('date','nunique'),first=('date','min'),last=('date','max')).reset_index()
mon['span']=(mon['last']-mon['first']).dt.days+1; mon['coverage']=mon.n/mon.span
keep=mon[(mon.n>=1500)&(mon.coverage>=0.70)]
out['monitors_total']=int(mon.shape[0]); out['monitors_kept']=int(keep.shape[0])
dom_counts=keep.groupby('State Name').size()
qual=[s for s,c in dom_counts.items() if c>=5]
# domain series
dk=d[d.set_index(['State Name','monitor']).index.isin(keep.set_index(['State Name','monitor']).index)]
series={}
horizon={}
for s in qual:
    g=dk[dk['State Name']==s].groupby('date').agg(y=('ppb','median'),nmon=('monitor','nunique'))
    g=g[g.nmon>=3]
    horizon[s]={'domain_days_ge3':int(len(g)),'span_days':int((g.index.max()-g.index.min()).days+1) if len(g) else 0,'monitors_kept':int(dom_counts[s])}
    series[s]=g['y']
qual_h=[s for s in qual if horizon[s]['span_days']>=2000 and horizon[s]['domain_days_ge3']>=1500]
out['domains_ge5_monitors']=qual; out['domains_horizon_pass']=qual_h; out['horizon']=horizon
g0 = len(qual)>=12 and len(qual_h)>=12 and 10<=out['target_median_ppb']<=80 and out['target_p99_ppb']<250 and out['negative_frac']<0.001
out['G0']={'pass':bool(g0),'licence':'EPA data public domain default 17 USC 105','licence_url':'https://pasteur.epa.gov/license/sciencehub-license.html'}
if not g0:
    (RES/'g0_g2_summary.json').write_text(json.dumps(out,indent=2,default=str)); print(json.dumps(out,indent=2,default=str)); raise SystemExit
# G1/G2 on qual_h (domains meeting all G0; disclosed)
# Note prereg G1.4 domains identical to G0 qualifying set: use qual_h as qualifying (horizon included)
blocks=[]; preds_all={}
def strategies(s):
    # s daily series reindexed calendar, NaN missing; predictions only where y observed and lag available
    idx=pd.date_range(s.index.min(),s.index.max(),freq='D'); y=s.reindex(idx)
    dfp=pd.DataFrame({'y':y},index=idx)
    dfp['S1_persistence']=y.shift(1)
    dfp['S2_trail7']=y.shift(1).rolling(7,min_periods=3).mean()
    dfp['S3_trail30']=y.shift(1).rolling(30,min_periods=10).mean()
    dfp['S4_seasonal365']=y.shift(365).fillna(dfp['S3_trail30'])
    # climatology past years +-15 doy: compute expanding by iterating years
    clim=pd.Series(np.nan,index=idx)
    doy=idx.dayofyear.values; years_arr=idx.year.values
    yv=y.values
    for yr in sorted(set(years_arr)):
        past=years_arr<yr
        if past.sum()<300: continue
        for dd in range(1,367):
            dist=np.minimum(np.abs(doy-dd),365-np.abs(doy-dd))
            vals=yv[past&(dist<=15)]; vals=vals[~np.isnan(vals)]
            if len(vals)>=10: clim[(years_arr==yr)&(doy==dd)]=np.median(vals)
    dfp['S5_climatology']=clim.fillna(dfp['S3_trail30'])
    # ridge monthly refit expanding
    lags=[1,2,3,7,14,30]
    X=np.column_stack([y.shift(l).values for l in lags]+[np.sin(2*np.pi*doy/365.25),np.cos(2*np.pi*doy/365.25)])
    pred=np.full(len(y),np.nan); months=idx.to_period('M')
    for m in sorted(set(months)):
        test=np.where(months==m)[0]; train=np.where(idx<idx[test[0]])[0]
        tr=[i for i in train if not np.isnan(yv[i]) and not np.isnan(X[i]).any()]
        if len(tr)<200: continue
        Xtr=X[tr]; mu=Xtr.mean(0); sd=Xtr.std(0); sd[sd==0]=1
        A=np.column_stack([np.ones(len(tr)),(Xtr-mu)/sd]); lam=10
        coef=np.linalg.solve(A.T@A+lam*np.eye(A.shape[1]),A.T@yv[tr])
        for i in test:
            if not np.isnan(X[i]).any(): pred[i]=np.r_[1,(X[i]-mu)/sd]@coef
    dfp['S6_ridge']=pred
    # leakage assertion: all features lag>=1 / past years / train < test month by construction
    return dfp
strat=['S1_persistence','S2_trail7','S3_trail30','S4_seasonal365','S5_climatology','S6_ridge']
for dom in qual_h:
    dfp=strategies(series[dom]); preds_all[dom]=dfp
    eval_df=dfp.iloc[365:].dropna(subset=['y'])
    season=np.where(eval_df.index.month.isin([12,1,2]),'DJF',np.where(eval_df.index.month.isin([3,4,5]),'MAM',np.where(eval_df.index.month.isin([6,7,8]),'JJA','SON')))
    # DJF year: Dec belongs next year season-year
    sy=eval_df.index.year.values+((eval_df.index.month==12).astype(int))
    eval_df=eval_df.assign(season=season,sy=sy)
    for (yy,se),g in eval_df.groupby(['sy','season']):
        gg=g.dropna(subset=strat)
        if len(gg)>=60:
            rmse={s:float(np.sqrt(np.mean((gg.y-gg[s])**2))) for s in strat}
            blocks.append({'domain':dom,'year':int(yy),'season':se,'n':len(gg),**rmse,'winner':min(rmse,key=rmse.get)})
B=pd.DataFrame(blocks); B.to_csv(RES/'g2_blocks.csv',index=False)
out['G1']={'duplicate_monitor_day_after_dedup':0,'date_parse_failures':out['date_parse_failures'],'domains':qual_h,'blocks_per_domain':B.groupby('domain').size().to_dict(),'leakage_assertion':'features lag>=1/past-year/train-before-test by construction'}
# G1 block completeness
med_blocks=float(B.groupby('domain').size().median()) if len(B) else 0
frac_domains_lt8=float((B.groupby('domain').size()<8).mean()) if len(B) else 1
g1 = out['date_parse_failures']==0 and frac_domains_lt8<=0.25
out['G1']['pass']=bool(g1); out['G1']['median_blocks_per_domain']=med_blocks
if not g1:
    (RES/'g0_g2_summary.json').write_text(json.dumps(out,indent=2,default=str)); print(json.dumps(out,indent=2,default=str)); raise SystemExit
# G2
win=B.winner.value_counts(normalize=True); wins=B.winner.value_counts()
overall={s:float(np.sqrt(np.average(B[s]**2,weights=B.n))) for s in strat}
best_fixed=min(overall,key=overall.get)
oracle_rmse=float(np.sqrt(np.average(B[strat].min(axis=1)**2,weights=B.n)))
headroom=1-oracle_rmse/overall[best_fixed]
# Kendall tau pairwise block rankings
from scipy.stats import kendalltau
taus=[]
ranks=B[strat].rank(axis=1)
for i,j in itertools.combinations(range(len(B)),2):
    if len(taus)>=20000: break
    t,_=kendalltau(ranks.iloc[i],ranks.iloc[j]); taus.append(t)
mean_tau=float(np.nanmean(taus))
top2=wins.index[:2].tolist()
domains_won={s:int(B[B.winner==s].domain.nunique()) for s in top2}
# phase crossover
first_year=B.year.min(); last_year=B.year.max()
def modal_share(sub):
    vc=sub.winner.value_counts(normalize=True); return vc.index[0],float(vc.iloc[0])
fy=modal_share(B[B.year==first_year]); ly=modal_share(B[B.year==last_year]); jja=modal_share(B[B.season=='JJA']); djf=modal_share(B[B.season=='DJF'])
phase = (fy[0]!=ly[0] or abs(fy[1]-ly[1])>=0.20 or jja[0]!=djf[0] or abs(jja[1]-djf[1])>=0.20)
checks={
 'domains_ge12':len(qual_h)>=12,'median_blocks_ge8':med_blocks>=8,
 'two_strategies_win_ge20pct':int((win>=0.20).sum())>=2,
 'oracle_headroom_ge3pct':headroom>=0.03,'mean_tau_lt0.80':mean_tau<0.80,
 'top2_each_win_ge4_domains':all(v>=4 for v in domains_won.values()),'phase_crossover':bool(phase)}
out['G2']={'pass':bool(all(checks.values())),'checks':checks,'blocks':int(len(B)),'win_share':win.to_dict(),'wins':wins.to_dict(),
 'overall_rmse':overall,'best_fixed':best_fixed,'oracle_rmse':oracle_rmse,'headroom_rel':headroom,'mean_pairwise_tau_sampled':mean_tau,
 'top2_domains_won':domains_won,'first_year_modal':fy,'last_year_modal':ly,'JJA_modal':jja,'DJF_modal':djf}
(RES/'g0_g2_summary.json').write_text(json.dumps(out,indent=2,default=str))
print(json.dumps(out,indent=2,default=str))
