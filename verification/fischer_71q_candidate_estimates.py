#!/usr/bin/env python3
"""Reconstruct local X statistics from supplied non-executing export.

This is a candidate, not an author-code reproduction. TREX correction is
single-qubit, not tensor-network error mitigation. Requires an IC cross-check.
"""
import argparse, csv, gzip, hashlib, json, math, random, statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC_SHA='e602c8e7df54d9d84c81897476e7a9bebcca9389101bedcb4d719657c57fdd93'
TN_SHA='cb0d4b749bb65d5d684bf7552201f66a7b92c546b2a85648958a8826cd9f91a6'
T=(0,7,14,21,28,35);P=0.8;C=256;M=1024

def hfile(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def decoded_mean(basis,counts,q):
    sign=-1 if basis[q].islower() else 1
    return sign*sum((1 if bits[70-q]=='0' else -1)*n for bits,n in counts.items())/M

def summarize(xs,p=P,shots=M):
    """xs: (selected_basis, corrected +/-1 conditional mean) per circuit."""
    n=len(xs)
    if n<2:raise ValueError('at least two circuits required')
    v=[m/p if selected else 0.0 for selected,m in xs]
    mu=statistics.mean(v)
    between=sum((a-mu)**2 for a in v)
    within=sum((1-m*m)/(p*p) for selected,m in xs if selected)
    shot_var=sum((1/p**2 if selected else 0.0) for selected,m in xs)/n-mu**2
    return {'mean':mu,'cluster_se':math.sqrt(between/(n*(n-1))),
      's37_se':math.sqrt(within/(n*n*shots)+between/(n*n)),
      'iid_shot_se':math.sqrt(max(0,shot_var)/(n*shots)),
      'selected':sum(selected for selected,_ in xs),
      'conditional_x_mean':statistics.mean(m for selected,m in xs if selected)}

def percentile(v,p):
    a=sorted(v);x=(len(a)-1)*p;i=int(x);w=x-i
    return a[i]*(1-w)+a[min(i+1,len(a)-1)]*w

def rowdata(root,manifest,row):
    info=manifest['rows'][row];p=root/info['file']
    if hfile(p)!=info['sha256']:raise ValueError('export row hash mismatch')
    with gzip.open(p,'rt') as f:
        data=[json.loads(line) for line in f]
    if len(data)!=C or any(x['circuit_index']!=i or sum(x['counts'].values())!=M for i,x in enumerate(data)):
        raise ValueError('bad row data')
    return data

def noisy_refs(p):
    if hfile(p)!=TN_SHA:raise ValueError('TN table hash mismatch')
    with open(p,newline='') as f:rows=list(csv.DictReader(f))
    result={}
    for t in T:
        matches=[x for x in rows if x['type']=='heisenberg_noisy' and float(x['b'])==0.7854 and float(x['h'])==0.1 and int(x['steps'])==t]
        if len(matches)!=1:raise ValueError('TN selection not unique')
        result[t]=float(matches[0]['val'])
    return result

def run(root,crosscheck,tn,reps=5000,seed=2026):
    root=Path(root);manifest=json.loads((root/'manifest.json').read_text());check=json.loads(Path(crosscheck).read_text())
    if manifest['input_sha256']!=SRC_SHA or check['input_sha256']!=SRC_SHA or len(check['rows'])!=13 or any(x['circuits']!=C or x['shots']!=C*M or x['row']!=i or x['export_sha256']!=manifest['rows'][i]['sha256'] for i,x in enumerate(check['rows'])):
        raise ValueError('input or IC cross-check missing or mismatch')
    calibration=rowdata(root,manifest,12)
    for x in calibration:
        if any(b.lower()!='z' for b in x['measurement_basis']):raise ValueError('TREX basis not Z')
    cal=[[decoded_mean(x['measurement_basis'],x['counts'],q) for q in T] for x in calibration]
    cal_means=[statistics.mean(v[i] for v in cal) for i in range(6)]
    exp=[];summ=[]
    for row,t in enumerate(T):
        if manifest['rows'][row]['num_steps']!=t:raise ValueError('time mismatch')
        data=rowdata(root,manifest,row);arr=[]
        for x in data:
            b=x['measurement_basis'];selected=b[t].lower()=='x'
            arr.append((selected,decoded_mean(b,x['counts'],t) if selected else 0.0))
        exp.append(arr);summ.append(summarize(arr))
    rng=random.Random(seed);u_reps=[[] for _ in T];v_reps=[[] for _ in T]
    for _ in range(reps):
        ci=[rng.randrange(C) for _ in range(C)]  # same calibration draw for all targets
        means=[sum(cal[j][i] for j in ci)/C for i in range(len(T))]
        for i in range(len(T)):
            if abs(means[i])<1e-12:raise ValueError('zero resampled calibration')
            er=[rng.randrange(C) for _ in range(C)]  # independently sampled settings per step
            u=sum(exp[i][j][1]/P if exp[i][j][0] else 0 for j in er)/C
            u_reps[i].append(u);v_reps[i].append(u/means[i])
    N=noisy_refs(tn); result=[]
    for i,t in enumerate(T):
        x=summ[i];u=x['mean'];calibration_mean=cal_means[i];v=u/calibration_mean;ref=N[t]
        def interval(a):return [percentile(a,.025),percentile(a,.975)]
        result.append({'steps':t,'signal_qubit_index':t,'x_basis_circuits':x['selected'],
          'U_raw':u,'U_raw_iid_shot_se':x['iid_shot_se'],'U_raw_cluster_se':x['cluster_se'],'U_raw_S37_se':x['s37_se'],
          'U_raw_cluster_bootstrap_95':interval(u_reps[i]),'conditional_x_mean':x['conditional_x_mean'],
          'trex_calibration_mean':calibration_mean,'U_trex_candidate':v,'U_trex_cluster_bootstrap_se':statistics.stdev(v_reps[i]),
          'U_trex_cluster_bootstrap_95':interval(v_reps[i]),'noisy_tn_reference':ref,
          'U_raw_relative_to_noisy':(u-ref)/ref,'U_trex_relative_to_noisy':(v-ref)/ref,
          'exact_reference':math.cos(.1)**t})
    return {'input_sha256':SRC_SHA,'reps':reps,'seed':seed,
      'scope':'candidate local X and single-qubit readout-only correction; no TEM; unknown author-code treatment and temporal/calibration covariance',
      'bootstrap':'circuit clusters within each experiment and calibration; shared calibration resampling across target qubits; assumes experiment and calibration clusters independent',
      'rows':result}

def main():
    p=argparse.ArgumentParser();p.add_argument('export_dir');p.add_argument('--bootstrap',type=int,default=5000);p.add_argument('--seed',type=int,default=2026);p.add_argument('--output',default=str(ROOT/'verification/fischer_71q_candidate_estimates.json'));p.add_argument('--csv-output',default=str(ROOT/'verification/fischer_71q_candidate_estimates.csv'));a=p.parse_args()
    if a.bootstrap<2:raise ValueError('need at least two bootstrap replicates')
    d=run(a.export_dir,ROOT/'verification/fischer_ic_crosscheck.json',ROOT/'sources/external/fischer_2026_share/71q_h600_s1500.csv',a.bootstrap,a.seed)
    Path(a.output).write_text(json.dumps(d,indent=2)+'\n')
    cols=['steps','x_basis_circuits','U_raw','U_raw_cluster_se','trex_calibration_mean','U_trex_candidate','U_trex_cluster_bootstrap_se','U_trex_95_lower','U_trex_95_upper','M_TEM_unavailable','noisy_tn_reference','exact_reference','U_trex_relative_to_noisy']
    with open(a.csv_output,'w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');writer.writeheader()
        for row in d['rows']:
            v=dict(row);v['U_trex_95_lower'],v['U_trex_95_upper']=row['U_trex_cluster_bootstrap_95'];v['M_TEM_unavailable']=''
            writer.writerow({k:v[k] for k in cols})
    print(json.dumps(d,indent=2))
if __name__=='__main__':main()
