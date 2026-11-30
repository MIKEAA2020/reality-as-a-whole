#!/usr/bin/env python3
"""Extract this exact supplied 71q file's bases/counts without pickle execution.

A deliberately narrow grammar, not a general pickle reader or sandbox. It accepts
only a hash-pinned byte sequence and fails closed on unexpected tokens/shapes.
Only the raw-shot portion is parsed; IC_shots is *not* exported or validated.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, math, os, pickletools
from pathlib import Path

SHA256 = 'e602c8e7df54d9d84c81897476e7a9bebcca9389101bedcb4d719657c57fdd93'
START = 752
LABELS = ['depth_0','depth_7','depth_14','depth_21','depth_28','depth_35',
          'pi/4+-0.15','pi/4+-0.1','pi/4+-0.05','pi/4+0.05','pi/4+0.1','pi/4+0.15','trex']
STEPS = [0,7,14,21,28,35,35,35,35,35,35,35,None]
B_VALS = [math.pi/4]*6 + [math.pi/4+x for x in (-.15,-.1,-.05,.05,.1,.15)] + [None]

class FormatError(ValueError):
    pass

class Tokens:
    def __init__(self, ops): self.it=iter(ops); self.buffer=None
    def get(self):
        if self.buffer is not None:
            value=self.buffer;self.buffer=None;return value
        for op,arg,pos in self.it:
            if op.name not in ('FRAME','MEMOIZE'): return (op.name,arg,pos)
        raise FormatError('unexpected end')
    def push(self, value):
        if self.buffer is not None: raise FormatError('lookahead overflow')
        self.buffer=value
    def expect(self, name):
        actual,arg,pos=self.get()
        if actual != name: raise FormatError(f'offset {pos}: expected {name}, got {actual}')
        return arg


def parse(ops, nrows=13, ncircuits=256, width=71, expected_shots=1024):
    """Yield (row, circuit, basis, dict), retaining at most the small bases matrix."""
    t=Tokens(ops); t.expect('EMPTY_LIST'); t.expect('MARK')
    bases=[]
    for _ in range(nrows):
        t.expect('EMPTY_LIST');t.expect('MARK'); row=[]
        for _ in range(ncircuits):
            basis=t.expect('SHORT_BINUNICODE')
            if len(basis)!=width or not set(basis)<=set('xXyYzZ'):
                raise FormatError('invalid measurement basis')
            row.append(basis)
        t.expect('APPENDS');bases.append(row)
    for row in range(nrows):
        t.expect('EMPTY_LIST');t.expect('EMPTY_LIST');t.expect('MARK')
        for circuit in range(ncircuits):
            t.expect('EMPTY_DICT'); counts={}; total=0
            while True:
                tok=t.get()
                if tok[0]!='MARK': t.push(tok);break
                while True:
                    op,key,pos=t.get()
                    if op=='SETITEMS':break
                    if op!='SHORT_BINUNICODE' or len(key)!=width or not set(key)<=set('01'):
                        raise FormatError(f'offset {pos}: invalid bitstring')
                    typ,count,ipos=t.get()
                    if typ not in ('BININT1','BININT2','BININT') or not isinstance(count,int) or count <= 0:
                        raise FormatError(f'offset {ipos}: invalid count')
                    if key in counts:raise FormatError(f'offset {pos}: duplicate outcome')
                    counts[key]=count;total+=count
            if not counts or total!=expected_shots:
                raise FormatError(f'row {row}, circuit {circuit}: total {total}, expected {expected_shots}')
            yield row,circuit,bases[row][circuit],counts
        t.expect('APPENDS');t.expect('APPEND')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('pickle');ap.add_argument('output_dir');args=ap.parse_args()
    src=Path(args.pickle);out=Path(args.output_dir)
    with src.open('rb') as f: actual=hashlib.file_digest(f,'sha256').hexdigest()
    if actual!=SHA256: raise FormatError('file SHA-256 mismatch; refusing file')
    out.mkdir(parents=True,exist_ok=True)
    existing=list(out.iterdir())
    if existing: raise FormatError('output directory must be empty')
    # Temporary names and a completion manifest distinguish partial output from success.
    metadata=[];writer=None;raw=None;current=None
    try:
        with src.open('rb') as f:
            f.seek(START)
            for row,circuit,basis,counts in parse(pickletools.genops(f)):
                if row!=current:
                    if writer:writer.close();raw.close()
                    current=row; name=f'row_{row:02d}.jsonl.gz.part'
                    raw=(out/name).open('wb'); writer=gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0)
                    metadata.append({'row':row,'label':LABELS[row],'num_steps':STEPS[row],
                        'h_stored':None if row==12 else 0.1,'h_paper':None if row==12 else 0.05,
                        'b_val':B_VALS[row], 'num_randomizations':256,'shots_per_randomization':1024,
                        'file':f'row_{row:02d}.jsonl.gz'})
                line={'circuit_index':circuit,'measurement_basis':basis,'counts':counts}
                writer.write((json.dumps(line,separators=(',',':'))+'\n').encode())
        if writer:writer.close();raw.close();writer=None;raw=None
        if len(metadata)!=13:raise FormatError('did not complete 13 rows')
        for m in metadata:
            old=out/(m['file']+'.part');new=out/m['file'];old.rename(new)
            with new.open('rb') as f:m['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
        manifest={'input_sha256':actual,'source':'user-supplied compressed pickle',
                  'method':'hash-pinned static opcode parsing; no pickle execution',
                  'index_semantics':'zero-based ordering in the supplied row; not an independently verified circuit identifier',
                  'notes':'Raw shots only. IC_shots not exported. Basis capitalization encodes twirling per supplied notebook. TREX fields not assigned.',
                  'rows':metadata}
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print('completed',len(metadata),'rows; outcomes',13*256,'; total shots',13*256*1024)
    finally:
        if writer:writer.close()
        if raw:raw.close()

if __name__=='__main__':main()
