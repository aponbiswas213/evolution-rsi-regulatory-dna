#!/usr/bin/env python3
"""Stage 5 / RSI v5: generation + specificity arena. See DESIGN/PREREG."""
import argparse, json, math, os, time
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/evolution-rsi')
OUT = os.path.join(ROOT, 'stage5_generation/results')
BASES = b'ACGT'
CODE = np.full(256, -1, dtype=np.int64)
for i, b in enumerate(BASES): CODE[b] = i
MOTIFS = [b'TGASTCA'.replace(b'S', b'C'), b'CCAAT', b'TATAAA', b'GGGCGG',
          b'CACGTG', b'TGACGTCA', b'WGATAR'.replace(b'W', b'A').replace(b'R', b'G'),
          b'CCRCC'.replace(b'R', b'G'), b'AAYAAAYA'.replace(b'Y', b'C'),
          b'TTTSSGCG'.replace(b'S', b'C')]
HIT = lambda y: (y[1] >= 1.0) and (y[0] < 0.5) and (y[2] < 0.5)  # K,H,SK
slack = lambda mu: np.minimum(np.minimum(mu[...,1]-1.0, 0.5-mu[...,0]), 0.5-mu[...,2])

def featurize(seqs):
    """5-mer counts (1024) for list of bytes length L."""
    n = len(seqs); L = len(seqs[0])
    arr = np.frombuffer(b''.join(seqs), dtype=np.uint8).reshape(n, L)
    code = CODE[arr]
    idx = np.zeros((n, L-4), dtype=np.int64)
    for i in range(5): idx = idx*4 + code[:, i:i+L-4]
    X = np.zeros((n, 1024), dtype=np.float32)
    np.add.at(X, (np.repeat(np.arange(n), L-4), idx.ravel()), 1.0)
    return X

def prep():
    cache = os.path.join(OUT, 'prepared.npz')
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=True)
        return {k: z[k] for k in z.files}
    from collections import defaultdict
    groups = defaultdict(dict)
    with open(os.path.join(ROOT, 'data/gosai/Table_S2__MPRA_dataset.txt')) as f:
        hdr = f.readline().strip().split('\t'); ix = {c: i for i, c in enumerate(hdr)}
        for line in f:
            p = line.rstrip('\n').split('\t')
            parts = p[ix['IDs']].split(':')
            if len(parts) < 5 or parts[4] not in ('R', 'A'): continue
            if len(parts[2]) != 1 or len(parts[3]) != 1: continue
            seq = p[ix['sequence']].encode()
            if len(seq) != 200: continue
            y = [float(p[ix[c]]) for c in ('K562_log2FC','HepG2_log2FC','SKNSH_log2FC')]
            groups[':'.join(parts[:4])][parts[4]] = (seq, y)
    loci = []
    for k, d in groups.items():
        if set(d) != {'R', 'A'}: continue
        (s1, y1), (s2, y2) = d['R'], d['A']
        if sum(a != b for a, b in zip(s1, s2)) != 1: continue
        loci.append((s1, y1, s2, y2))
    rng = np.random.default_rng(20261220); rng.shuffle(loci)
    print('paired loci', len(loci), flush=True)
    def pack(rows):  # rows: (cand_seq,cand_y,oracle_seq,oracle_y)
        return (np.array([r[0] for r in rows]), np.array([r[1] for r in rows]),
                np.array([r[2] for r in rows]), np.array([r[3] for r in rows]))
    prior = [(a, ya, b, yb) for a, ya, b, yb in loci[:40000]]
    def split(rows):
        out = []
        for a, ya, b, yb in rows:
            out.append((a, ya, b, yb) if rng.random() < 0.5 else (b, yb, a, ya))
        return out
    val = split(loci[40000:60000]); camp = split(loci[60000:120000])
    data = {}
    for name, rows in [('prior', prior), ('val', val), ('camp', camp)]:
        c, cy, o, oy = pack(rows)
        data[name+'_cand'] = c; data[name+'_cand_y'] = cy
        data[name+'_oracle'] = o; data[name+'_oracle_y'] = oy
    os.makedirs(OUT, exist_ok=True); np.savez(cache, **data)
    return data

class Surrogate:
    def __init__(self, data):
        seqs = list(data['prior_cand']) + list(data['prior_oracle'])
        y = np.vstack([data['prior_cand_y'], data['prior_oracle_y']])
        X = featurize(seqs); self.mu_x = X.mean(0); Xc = X - self.mu_x
        self.mu_y = y.mean(0)
        A = Xc.T @ Xc + 30.0*np.eye(1024, dtype=np.float32)
        self.W = np.linalg.solve(A, Xc.T @ (y - self.mu_y)).astype(np.float32)
        pred = self.predict_X(X)
        self.sigma = (y - pred).std(0)
        from scipy.stats import spearmanr
        self.spear = [float(spearmanr(y[:, i], pred[:, i]).statistic) for i in range(3)]
    def predict_X(self, X): return (X - self.mu_x) @ self.W + self.mu_y
    def predict(self, seqs): return self.predict_X(featurize(seqs))

_FEAT_CACHE={}
class Arena:
    """One seed's campaign: candidate pool + oracle-only alleles."""
    def __init__(self, data, sur, split, seed, pool_n=40000):
        rng = np.random.default_rng(seed)
        idx = rng.choice(len(data[split+'_cand']), size=min(pool_n, len(data[split+'_cand'])),
                         replace=False)
        self.cand = [bytes(s) for s in data[split+'_cand'][idx]]
        self.cand_y = data[split+'_cand_y'][idx]
        self.oracle = {bytes(s): data[split+'_oracle_y'][i] for s, i in
                       zip(data[split+'_oracle'][idx], idx)}
        if split not in _FEAT_CACHE:
            Xall = featurize([bytes(x) for x in data[split+'_cand']])
            _FEAT_CACHE[split] = (Xall, sur.predict_X(Xall))
        Xall, muall = _FEAT_CACHE[split]
        self.X = Xall[idx]; self.mu = muall[idx]
        self.score = slack(self.mu)
        from scipy.stats import norm
        self.pscore = (norm.cdf((self.mu[:,1]-1.0)/sur.sigma[1]) *
                       norm.cdf((0.5-self.mu[:,0])/sur.sigma[0]) *
                       norm.cdf((0.5-self.mu[:,2])/sur.sigma[2]))
        self.sur = sur

FIXED_POLICY = dict(gen_frac=0.5, p_point1=0.7, p_point23=0.1, p_motif=0.1,
                    p_cross=0.1, n_parents=20, parent_temp=0.5, pool_explore=0.1, a_inh=0.47, a_red=0.41)
POOL_W = dict(a_inh=0.47, a_nov=0.38, a_red=0.41)

def mutants_of(parent):
    out = []
    for pos in range(200):
        for b in BASES:
            if b != parent[pos]:
                out.append(parent[:pos] + bytes([b]) + parent[pos+1:])
    return out

def generate(arena, policy, revealed, n_gen, rng, queried):
    """revealed: list of (seq,y). Returns generated seqs to submit."""
    if not revealed or n_gen <= 0: return []
    margins = np.array([min(y[1]-1.0, 0.5-y[0], 0.5-y[2]) for _, y in revealed])
    order = np.argsort(-margins)
    parents = [revealed[i][0] for i in order[:policy['n_parents']]]
    cand, seen = [], set()
    def add(seqs):
        for s in seqs:
            if s not in queried and s not in seen:
                seen.add(s); cand.append(s)
    # point1: all single mutants, surrogate-screened via exact linear delta
    n1 = int(n_gen * policy['p_point1']) + 1
    sur = arena.sur
    scored = []  # (score, seq)
    for p in parents:
        code = CODE[np.frombuffer(p, dtype=np.uint8)]
        kidx = np.zeros(196, dtype=np.int64)
        for i in range(5): kidx = kidx*4 + code[i:i+196]
        mu_p = sur.predict([p])[0]
        # delta[pos, base] = sum over windows covering pos of W[new]-W[old]
        delta = np.zeros((200, 4, 3), dtype=np.float64)
        powers = np.array([256, 64, 16, 4, 1])
        for shift in range(5):
            starts = np.arange(max(0, 0), 196)
            pos = starts + shift
            old = kidx[starts]
            base_old = code[pos]
            for b in range(4):
                new = old + (b - base_old) * powers[shift]
                delta[pos, b] += sur.W[new] - sur.W[old]
        mus = mu_p[None, None, :] + delta
        sc = slack(mus)
        flat = np.argsort(-sc.ravel())[:max(n1, 30)]
        for f in flat:
            pos, b = divmod(int(f), 4)
            if b == code[pos]: continue
            s = p[:pos] + bytes([BASES[b]]) + p[pos+1:]
            if s not in queried: scored.append((float(sc[pos, b]), s))
    scored.sort(key=lambda t: -t[0])
    add([s for _, s in scored[:max(n1*3, n1)]])
    # other operators sampled
    def rand_parent():
        w = np.exp((margins[order[:len(parents)]] - margins[order[0]]) /
                   max(policy['parent_temp'], 0.05))
        return parents[rng.choice(len(parents), p=w/w.sum())]
    for op, frac in [('point23', policy['p_point23']), ('motif', policy['p_motif']),
                     ('cross', policy['p_cross'])]:
        k = int(n_gen * frac * 4) + 2; made = []
        for _ in range(k):
            p = bytearray(rand_parent())
            if op == 'point23':
                for pos in rng.choice(200, size=rng.integers(2, 4), replace=False):
                    p[pos] = BASES[rng.integers(4)]
            elif op == 'motif':
                m = MOTIFS[rng.integers(len(MOTIFS))]
                pos = rng.integers(0, 200-len(m)); p[pos:pos+len(m)] = m
            else:
                q = rand_parent(); a, b = sorted(rng.choice(200, 2, replace=False))
                p[a:b] = q[a:b]
            made.append(bytes(p))
        made = [m for m in dict.fromkeys(made) if m not in queried]
        if made:
            sc = slack(arena.sur.predict(made))
            add([made[i] for i in np.argsort(-sc)[:int(n_gen*frac)+2]])
    if len(cand) > n_gen:
        sc = slack(arena.sur.predict(cand))
        cand = [cand[i] for i in np.argsort(-sc)[:n_gen]]
    return cand

def run_arm(arena, arm, seed, budget=5000, batch=250, policy=None,
            adapt=None, ledger=None):
    """adapt(policy, round)->new policy or None (RSI). Returns metrics."""
    rng = np.random.default_rng(seed * 7919 + hash(arm) % 10007)
    policy = dict(policy or FIXED_POLICY)
    queried, revealed, hits, gen_q, gen_match, gen_hits = set(), [], 0, 0, 0, 0
    pool_order = np.argsort(-(arena.pscore if arm == 'greedyP' else arena.score))
    rand_order = rng.permutation(len(arena.cand)); ptr = {'pool': 0, 'rand': 0}
    Xn = arena.X / (np.linalg.norm(arena.X, axis=1, keepdims=True) + 1e-9)
    adaptations = []
    def submit_pool(i):
        nonlocal hits
        s = arena.cand[i]
        if s in queried: return False
        queried.add(s); y = arena.cand_y[i]; revealed.append((s, y))
        h = HIT(y); hits += h
        if ledger is not None: ledger.append((arm, seed, 'pool', s.decode(), *y, int(h)))
        return True
    def submit_gen(s):
        nonlocal hits, gen_q, gen_match, gen_hits
        if s in queried: return False
        queried.add(s); gen_q += 1
        y = arena.oracle.get(s)
        if y is None:
            if ledger is not None: ledger.append((arm, seed, 'gen_miss', s.decode(), None, None, None, 0))
            return True
        gen_match += 1; revealed.append((s, y)); h = HIT(y)
        hits += h; gen_hits += h
        if ledger is not None: ledger.append((arm, seed, 'gen_match', s.decode(), *y, int(h)))
        return True
    def next_pool(explore=0.0):
        while ptr['pool'] < len(pool_order):
            if explore and rng.random() < explore:
                i = int(rand_order[ptr['rand'] % len(rand_order)]); ptr['rand'] += 1
            else:
                i = int(pool_order[ptr['pool']]); ptr['pool'] += 1
            if arena.cand[i] not in queried: return i
        return None
    def pool_evo_batch(n):
        # shortlist by score, then inherit/novelty/redundancy greedy pick
        short = [i for i in pool_order[:4000] if arena.cand[i] not in queried][:350]
        if not short: return 0
        short = np.array(short)
        base = arena.score[short].copy()
        if revealed:
            hit_seqs = [s for s, y in revealed if HIT(y)] or \
                       [s for s, y in sorted(revealed, key=lambda t: -min(t[1][1]-1, .5-t[1][0], .5-t[1][2]))[:10]]
            H = featurize(hit_seqs); Hn = H/(np.linalg.norm(H, axis=1, keepdims=True)+1e-9)
            base = base + policy.get('a_inh',0.47) * (Xn[short] @ Hn.T).max(1)
        gram = Xn[short] @ Xn[short].T
        picked = []; red = np.zeros(len(short)); taken = np.zeros(len(short), bool)
        for _ in range(min(n, len(short))):
            sc = base - policy.get('a_red',0.41) * red; sc[taken] = -1e9
            j = int(np.argmax(sc)); picked.append(j); taken[j] = True
            red = np.maximum(red, gram[:, j])
        return sum(submit_pool(int(short[j])) for j in picked)
    total = 0
    while total < budget:
        n = min(batch, budget - total); done = 0
        if arm == 'random':
            while done < n:
                i = int(rand_order[ptr['rand']]); ptr['rand'] += 1
                done += submit_pool(i)
        elif arm in ('greedy', 'greedyP'):
            while done < n:
                i = next_pool(); done += submit_pool(i)
        elif arm in ('pool_evo', 'rsi_pool'):
            done = pool_evo_batch(n)
            while done < n:
                i = next_pool(); done += submit_pool(i)
        elif arm in ('gen_fixed', 'rsi_v5'):
            n_gen = int(n * policy['gen_frac']) if revealed else 0
            gens = generate(arena, policy, revealed, n_gen, rng, queried)
            for s in gens: done += submit_gen(s)
            while done < n:
                i = next_pool(policy['pool_explore']); done += submit_pool(i)
        total += done
        if adapt and arm in ('rsi_v5', 'rsi_pool') and total in (1000, 2000, 3000, 4000):
            newp, info = adapt(policy, total)
            adaptations.append(info)
            if newp is not None: policy = newp
    return dict(arm=arm, seed=seed, queries=total, hits=int(hits),
                hit_rate=hits/total, gen_queries=gen_q, gen_matches=gen_match,
                gen_hits=int(gen_hits), final_policy=policy, adaptations=adaptations)

def make_adapt(data, sur, arm):
    val_arenas = [Arena(data, sur, 'val', 5000+s, pool_n=20000) for s in range(2)]
    def adapt(policy, total):
        rng = np.random.default_rng(total)
        cands = [dict(policy)]
        for _ in range(8):
            p = dict(policy)
            if arm == 'rsi_v5':
                for k in ('gen_frac', 'p_point1', 'p_point23', 'p_motif', 'p_cross', 'pool_explore'):
                    p[k] = float(np.clip(p[k] * math.exp(rng.normal(0, 0.5)), 0.0, 0.95))
                s = p['p_point1']+p['p_point23']+p['p_motif']+p['p_cross']
                for k in ('p_point1','p_point23','p_motif','p_cross'): p[k] /= s
                p['n_parents'] = int(np.clip(p['n_parents'] + rng.integers(-10, 16), 5, 60))
                p['parent_temp'] = float(np.clip(p['parent_temp']*math.exp(rng.normal(0,.4)), .05, 2))
            else:
                p['gen_frac'] = 0.0
                p['a_inh'] = float(np.clip(p.get('a_inh',0.47)*math.exp(rng.normal(0,0.5)),0,1.5))
                p['a_red'] = float(np.clip(p.get('a_red',0.41)*math.exp(rng.normal(0,0.5)),0,1.5))
                p['pool_explore'] = float(np.clip(p['pool_explore']*math.exp(rng.normal(0,0.5)),0,0.5))
            cands.append(p)
        rates = []
        for ci, p in enumerate(cands):
            rs = []
            for vi, va in enumerate(val_arenas):
                r = run_arm(va, 'gen_fixed' if arm == 'rsi_v5' else 'pool_evo',
                            9000+vi, budget=1000, batch=250, policy=p)
                rs.append(r['hit_rate'])
            rates.append(rs)
        rates = np.array(rates); means = rates.mean(1)
        best = int(np.argmax(means[1:])) + 1
        margin = means[best] - means[0]; sd = rates[0].std(ddof=1) if len(rates[0]) > 1 else 0
        adopt = bool(margin > sd and margin > 0)
        info = dict(at=total, incumbent_rate=float(means[0]), best_rate=float(means[best]),
                    margin=float(margin), incumbent_sd=float(sd), adopted=adopt,
                    best_policy=cands[best])
        return (cands[best] if adopt else None), info
    return adapt

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mode', default='smoke')
    a = ap.parse_args(); t0 = time.time()
    data = prep(); sur = Surrogate(data)
    print('surrogate prior spearman K/H/SK', sur.spear, 'sigma', sur.sigma, flush=True)
    prev = {}
    for split in ('prior', 'val', 'camp'):
        y = data[split+'_cand_y']
        prev[split] = float(((y[:,1]>=1)&(y[:,0]<.5)&(y[:,2]<.5)).mean())
        yo = data[split+'_oracle_y']
        prev[split+'_oracle'] = float(((yo[:,1]>=1)&(yo[:,0]<.5)&(yo[:,2]<.5)).mean())
    print('specificity prevalence', prev, flush=True)
    if a.mode == 'smoke':
        arena = Arena(data, sur, 'camp', 1000)
        # alt rank diagnostic: top-50 predicted parents, rank of oracle allele
        ranks = []
        oracle_by_cand = {}
        # rebuild mapping candidate->oracle for this arena via oracle dict reverse lookup not possible;
        # use data directly for first 20000 camp loci
        cand = [bytes(s) for s in data['camp_cand'][:20000]]
        mu = sur.predict(cand); sc = slack(mu)
        for i in np.argsort(-sc)[:50]:
            muts = mutants_of(cand[i]); msc = slack(sur.predict(muts))
            alt = bytes(data['camp_oracle'][i])
            if alt in muts:
                ranks.append(int((msc > msc[muts.index(alt)]).sum()) + 1)
        print('alt rank among 600 mutants: median', float(np.median(ranks)),
              'mean', float(np.mean(ranks)), 'frac top10', float(np.mean(np.array(ranks)<=10)),
              'top50', float(np.mean(np.array(ranks)<=50)), flush=True)
        ledger = []
        for arm in ('random', 'greedy', 'greedyP', 'gen_fixed'):
            r = run_arm(arena, arm, 1000, budget=1000, ledger=ledger)
            print('SMOKE', {k: r[k] for k in ('arm','hits','hit_rate','gen_queries','gen_matches','gen_hits')}, flush=True)
        json.dump(dict(spearman=sur.spear, prevalence=prev, alt_ranks=ranks),
                  open(os.path.join(OUT, 'smoke.json'), 'w'), indent=1)
    else:
        arms = ['random','greedy','greedyP','pool_evo','gen_fixed','rsi_v5','rsi_pool']
        results, ledger = [], []
        adapt_v5 = make_adapt(data, sur, 'rsi_v5')
        adapt_pool = make_adapt(data, sur, 'rsi_pool')
        for seed in range(1000, 1008):
            arena = Arena(data, sur, 'camp', seed)
            for arm in arms:
                adapt = adapt_v5 if arm == 'rsi_v5' else adapt_pool if arm == 'rsi_pool' else None
                r = run_arm(arena, arm, seed, budget=5000, adapt=adapt, ledger=ledger)
                results.append(r)
                print(seed, arm, round(r['hit_rate']*100,3), r['hits'],
                      'gen', r['gen_queries'], r['gen_matches'], r['gen_hits'],
                      'adopt', sum(x['adopted'] for x in r['adaptations']),
                      f"{time.time()-t0:.0f}s", flush=True)
        json.dump(results, open(os.path.join(OUT, 'results_full.json'), 'w'), indent=1, default=str)
        with open(os.path.join(OUT, 'ledger_full.tsv'), 'w') as f:
            f.write('arm\tseed\tkind\tseq\tK562\tHepG2\tSKNSH\thit\n')
            for row in ledger: f.write('\t'.join('' if v is None else str(v) for v in row)+'\n')
        json.dump(dict(spearman=sur.spear, prevalence=prev),
                  open(os.path.join(OUT, 'meta.json'), 'w'), indent=1)
    print('done', time.time()-t0)

if __name__ == '__main__': main()
