"""Summarize user-shared Fischer TN outputs; no supplied code is executed.

These are author-supplied (unverified-provenance) precomputed simulation
numbers, not raw hardware data, a TN reproduction, or experiential evidence.
"""
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'sources/external/fischer_2026_share'
OUT=ROOT/'verification/fischer_shared_tn_benchmark.csv'
HASHES={
'51q_h600_s1500.csv':'23422a7939482b77c1d69fb8a986da7f7a83112f0f69e2b46697f43a7f5d1151',
'71q_h600_s1500.csv':'cb0d4b749bb65d5d684bf7552201f66a7b92c546b2a85648958a8826cd9f91a6',
'91q_h600_s1500.csv':'1e25c4855190c2260f68aaf5605f1b50d5cf5161fb01195b838bcc5627807474',
'README_raw_data.ipynb':'de5ae2eba294151ed0de9d3fd0f1f3224381935551b791f4d6371292e5534d23',
}

def verify_inputs():
    for name,expected in HASHES.items():
        if hashlib.sha256((SRC/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Input checksum differs: '+name)
    notebook=json.loads((SRC/'README_raw_data.ipynb').read_text())
    text='\n'.join(''.join(c.get('source',[])) for c in notebook['cells'])
    if 'differ by a factor of 2' not in text:
        raise ValueError('Notebook h-convention documentation not found')

def build():
    verify_inputs();out=[]
    for n in (51,71,91):
        with (SRC/f'{n}q_h600_s1500.csv').open(newline='') as f: rows=list(csv.DictReader(f))
        for stored_h in (0.,.1,.2,.3):
            def selected(kind):
                found=[r for r in rows if r['type']==kind and abs(float(r['b'])-.7854)<1e-8 and abs(float(r['h'])-stored_h)<1e-8 and int(r['steps'])==(n-1)//2]
                if len(found)!=1: raise ValueError((n,stored_h,kind,len(found)))
                return found[0]
            H=selected('heisenberg_noiseless');S=selected('schroedinger_noiseless')
            t=int(H['steps']);exact=math.cos(stored_h)**t
            out.append({'qubits':n,'steps':t,'h_paper':format(stored_h/2,'.2f'),
                'h_stored':format(stored_h,'.1f'),'b_stored':H['b'],
                'exact_dual_unitary':format(exact,'.16g'),
                'heisenberg_bdim':int(H['bdim']),'heisenberg_val':H['val'],
                'heisenberg_minus_exact':format(float(H['val'])-exact,'.16g'),
                'schroedinger_bdim':int(S['bdim']),'schroedinger_val':S['val'],
                'schroedinger_minus_exact':format(float(S['val'])-exact,'.16g')})
    return out

def main():
    rows=build()
    with OUT.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");writer.writeheader();writer.writerows(rows)
    print(f'{len(rows)} dual-unitary reference comparisons written to {OUT.relative_to(ROOT)}')

if __name__=='__main__':main()
