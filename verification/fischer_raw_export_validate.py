#!/usr/bin/env python3
"""Check and summarize a finished JSONL export; not a physics estimator."""
import argparse, gzip, hashlib, json, math
from pathlib import Path

def validate(root):
    root=Path(root); manifest=json.loads((root/'manifest.json').read_text())
    if len(manifest['rows'])!=13: raise ValueError('expected 13 rows')
    result=[]
    for i,m in enumerate(manifest['rows']):
        if m['row']!=i or m['file']!=f'row_{i:02d}.jsonl.gz':raise ValueError('row mismatch')
        path=root/m['file']
        with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        if digest!=m['sha256']: raise ValueError('hash mismatch')
        sizes=[];total=0
        with gzip.open(path,'rt',encoding='utf-8') as f:
            for j,line in enumerate(f):
                x=json.loads(line);basis=x['measurement_basis'];counts=x['counts']
                if x['circuit_index']!=j or len(basis)!=71 or not set(basis)<=set('xXyYzZ'):
                    raise ValueError(f'bad basis/index row {i} circuit {j}')
                if not all(len(k)==71 and set(k)<=set('01') and type(v)==int and v>0 for k,v in counts.items()):raise ValueError('bad count')
                shots=sum(counts.values())
                if shots!=1024:raise ValueError('bad shots')
                total+=shots;sizes.append(len(counts))
        if len(sizes)!=256:raise ValueError('bad randomization count')
        result.append({'row':i,'label':m['label'],'num_steps':m['num_steps'],'b_val':m['b_val'],
                       'randomizations':len(sizes),'total_shots':total,
                       'distinct_outcome_counts_min':min(sizes),'distinct_outcome_counts_max':max(sizes),
                       'distinct_outcome_counts_mean':sum(sizes)/len(sizes)})
    return {'input_sha256':manifest['input_sha256'],'scope':'post-export consistency checks, not independent verification of source-to-row mapping or estimators',
            'rows':result,'total_shots':sum(x['total_shots'] for x in result)}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('export_dir');p.add_argument('output');a=p.parse_args()
    result=validate(a.export_dir);Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
