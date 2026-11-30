#!/usr/bin/env python3
"""Cross-check serialized IC_shots against raw JSON export, without unpickling.

Specific to one hash-pinned file and its observed serialized layout. Fails
closed on unexpected grammar, order, values, counts, duplicate tuples or EOF.
"""
import argparse, collections, gzip, hashlib, json, pickletools, sys
from pathlib import Path
try:
    from verification.fischer_raw_static_export import SHA256, Tokens, FormatError
except ModuleNotFoundError:
    from fischer_raw_static_export import SHA256, Tokens, FormatError

IC_START=253650004

def decode(basis, ic):
    """Map notebook IC labels to raw bitstring using empirically tested mapping."""
    axes={'z':0,'x':2,'y':4}
    if len(basis)!=len(ic):raise FormatError('length mismatch')
    bits=[]
    for b,v in zip(basis,ic):
        if b.lower() not in axes or type(v) is not int or v not in range(6) or v//2 != axes[b.lower()]//2:
            raise FormatError('IC axis mismatch')
        bits.append(str((v & 1) ^ int(b.islower())))
    return ''.join(reversed(bits))

def ic_dict(t,width=71):
    t.expect('EMPTY_DICT'); seen=[]
    while True:
        op=t.get()
        if op[0]!='MARK':t.push(op);break
        while True:
            op=t.get()
            if op[0]=='SETITEMS':break
            if op[0]!='MARK':raise FormatError(f'expected tuple MARK, got {op}')
            vals=[]
            for _ in range(width):
                x=t.expect('BININT1')
                if x not in range(6):raise FormatError('bad IC value')
                vals.append(x)
            t.expect('TUPLE');name,count,pos=t.get()
            if name not in ('BININT1','BININT2','BININT') or type(count)!=int or count<=0:raise FormatError('invalid count')
            seen.append((vals,count))
    return seen

def run(src,export):
    src,export=Path(src),Path(export)
    with src.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SHA256:raise FormatError('incorrect source hash')
    manifest=json.loads((export/'manifest.json').read_text());result=[]
    with src.open('rb') as f:
        f.seek(IC_START); t=Tokens(pickletools.genops(f))
        for row in range(13):
            path=export/manifest['rows'][row]['file']
            with path.open('rb') as inp:
                if hashlib.file_digest(inp,'sha256').hexdigest()!=manifest['rows'][row]['sha256']:raise FormatError('export hash mismatch')
            t.expect('EMPTY_LIST');t.expect('EMPTY_LIST');t.expect('MARK'); outcomes=0;shots=0
            with gzip.open(path,'rt') as inp:
                for c,line in enumerate(inp):
                    if c>=256:raise FormatError('too many circuits')
                    raw=json.loads(line)
                    if raw['circuit_index']!=c:raise FormatError('bad index')
                    pairs=ic_dict(t); seen=set()
                    for vals,count in pairs:
                        key=decode(raw['measurement_basis'],vals)
                        if key in seen or raw['counts'].get(key)!=count:raise FormatError(f'mismatch row {row} circuit {c}')
                        seen.add(key);shots+=count
                    if len(seen)!=len(raw['counts']):raise FormatError('outcomes missing')
                    outcomes+=len(seen)
                if c!=255:raise FormatError('wrong circuit count')
            t.expect('APPENDS');t.expect('APPEND')
            result.append({'row':row,'label':manifest['rows'][row]['label'],'circuits':256,'distinct_outcomes':outcomes,'shots':shots,'export_sha256':manifest['rows'][row]['sha256']})
            print('checked',row,manifest['rows'][row]['label'],'outcomes',outcomes,flush=True)
        print('IC segment end offset',f.tell(),flush=True)
    return {'input_sha256':SHA256,'method':'non-executing serialized IC tuple to raw count comparison',
            'mapping':'IC axis z/x/y -> 0/2/4 plus corrected bit; corrected bit = reversed raw bit XOR lowercase(basis)',
            'scope':'checks supplied raw-to-IC encoding and pairing, not independent hardware or author-code validation',
            'rows':result}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('pickle');ap.add_argument('export_dir');ap.add_argument('output');a=ap.parse_args()
    data=run(a.pickle,a.export_dir);Path(a.output).write_text(json.dumps(data,indent=2)+'\n')
