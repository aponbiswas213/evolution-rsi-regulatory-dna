import pandas as pd, numpy as np, json, hashlib, os
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT=os.path.dirname(BASE)
cols=['ID','cell_type','sat_ref_parent','sat_ref','allele','window','chr','pos','ref','alt','mut_pos','mut_base','is_haplo','oligomut','DNA_mean','log2FC','log2FC_baseline','log2Skew']
d=pd.read_csv(f'{BASE}/data/data/satmut/satmut.txt.gz',sep='\t',usecols=cols,dtype={'chr':str},low_memory=False)
final128=list(pd.read_csv(f'{BASE}/data/data/satmut/satmut_final_128elements.txt',sep='\t').sat_ref_parent)
d128=d[d.sat_ref_parent.isin(set(final128))].copy()
primary=d128[(d128.allele.isin(['R','A']))&(d128.is_haplo==False)].copy()
cres=sorted(primary.sat_ref_parent.unique())
# coverage
rows=[]
for keys,x in primary[primary.oligomut!='m0'].groupby(['sat_ref_parent','sat_ref','allele','cell_type']):
    rows.append(dict(cre=keys[0],sat_ref=keys[1],allele=keys[2],cell=keys[3],n=len(x),
        uniq=x.groupby(['mut_pos','mut_base']).ngroups,missing=int(x.log2Skew.isna().sum()),
        dna_median=float(x.DNA_mean.median())))
cov=pd.DataFrame(rows); cov['coverage']=cov.uniq/600
cov.to_csv(f'{BASE}/results/audit_coverage.csv',index=False)
# parent reconstruction from alt sets (one cell enough; check both agree)
parents={}
for sat_ref,x in primary[primary.oligomut!='m0'].groupby('sat_ref'):
    seq=[]
    for pos in range(1,201):
        alts=set(x[x.mut_pos==pos].mut_base)
        rem=[b for b in 'ACGT' if b not in alts]
        seq.append(rem[0] if len(rem)==1 else 'N')
    parents[sat_ref]=''.join(seq)
# verify vs meta sequences where available
meta=pd.read_csv(f'{BASE}/data/data/satmut/satmut_meta.txt',sep='\t',dtype=str)
meta_map={r.final_id[:-3]:r.sequence for r in meta.itertuples() if str(r.final_id).endswith(':m0')}
agree=[parents[k]==v for k,v in meta_map.items() if k in parents]
# Kircher overlap: coords (assembly caveat) + 31mer identity
k=pd.read_csv(f'{ROOT}/stage6_saturation/data/Kircher_GRCh38_ALL.tsv',sep='\t',dtype={'Chromosome':str})
kint=k.groupby(['Element','Chromosome']).Position.agg(['min','max']).reset_index()
kparents=json.load(open(f'{ROOT}/stage6_saturation/data/parents_from_ref.json'))
def kmers(s,k=31): return {s[i:i+k] for i in range(len(s)-k+1)}
k_km={e:kmers(v['seq']) for e,v in kparents.items()}
overlaps=[]; maxshare=[]
for cre in cres:
    chrom,centre=cre.split(':')[0],int(cre.split(':')[1])
    coord=[r.Element for r in kint.itertuples() if str(chrom)==str(r.Chromosome) and not (centre+99<r.min-1000 or centre-100>r.max+1000)]
    # sequence: use R background parent
    rseq=[v for kk,v in parents.items() if kk.startswith(cre.rsplit(':wC',1)[0]) or True]
    # sat_ref for this cre, allele R
    cand=[s for s in primary[primary.sat_ref_parent==cre].sat_ref.unique() if ':R:' in s or s.endswith(':R:wC')]
    seq=parents[cand[0]] if cand else ''
    sk=kmers(seq); shares={e:len(sk&v)/max(1,len(sk)) for e,v in k_km.items()}
    best=max(shares,key=shares.get); maxshare.append((cre,best,shares[best]))
    if coord or shares[best]>=0.5: overlaps.append(dict(cre=cre,coord=coord,best_kircher=best,kmer_share=shares[best]))
maxshare_sorted=sorted(maxshare,key=lambda x:-x[2])[:10]
eligible=[c for c in cres if c not in {o['cre'] for o in overlaps}]
order=sorted(eligible,key=lambda c:hashlib.sha256(('stage10|'+c).encode()).hexdigest())
valid,test=order[:28],order[28:128]
split=dict(eligible=eligible,validation=valid,test=test,excluded_overlap=overlaps)
json.dump(split,open(f'{BASE}/results/split_manifest.json','w'),indent=1)
audit=dict(archive_md5='0043848d7658ac5cf402634b9685102e',licence='CC BY-NC 4.0',zenodo='10.5281/zenodo.15297965',
 rows_total=int(len(d)),rows_128=int(len(d128)),cre_128=128,primary_cre=int(len(cres)),
 pair_cre_excluded=int(128-len(cres)),primary_rows=int(len(primary)),backgrounds=int(primary.sat_ref.nunique()),
 cells=primary.cell_type.value_counts().to_dict(),alleles=primary.allele.value_counts().to_dict(),
 coverage_min=float(cov.coverage.min()),coverage_mean=float(cov.coverage.mean()),coverage_median=float(cov.coverage.median()),
 missing_labels=int(cov.missing.sum()),duplicates=int((cov.n-cov.uniq).sum()),
 dna_median_min=float(cov.dna_median.min()),parent_meta_agree=f"{sum(agree)}/{len(agree)}",
 parent_N_max=int(max(v.count('N') for v in parents.values())),
 kircher_overlaps=overlaps,top_kmer_shares=[dict(cre=a,kircher=b,share=c) for a,b,c in maxshare_sorted],
 eligible=int(len(eligible)),validation_n=len(valid),test_n=len(test),
 delta_definition='log2Skew = log2FC - log2FC_baseline (verified numerically in audit script output check below)',
 skew_identity_maxerr=float((primary.log2Skew-(primary.log2FC-primary.log2FC_baseline)).abs().max()))
json.dump(audit,open(f'{BASE}/results/audit.json','w'),indent=1)
json.dump(parents,open(f'{BASE}/results/parent_sequences.json','w'),indent=1)
print(json.dumps(audit,indent=1))
print('valid',valid); print('test n',len(test))
