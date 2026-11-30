import pickletools, unittest
from verification.fischer_raw_static_export import parse, FormatError

def ops(items):
    class O:
        def __init__(self,n):self.name=n
    return ((O(n),v,i) for i,(n,v) in enumerate(items))

def fixture():
    return [('EMPTY_LIST',None),('MARK',None),('EMPTY_LIST',None),('MARK',None),
            ('SHORT_BINUNICODE','Xz'),('APPENDS',None),('EMPTY_LIST',None),('EMPTY_LIST',None),('MARK',None),
            ('EMPTY_DICT',None),('MARK',None),('SHORT_BINUNICODE','01'),('MEMOIZE',None),('BININT1',3),
            ('SHORT_BINUNICODE','11'),('BININT1',1),('SETITEMS',None),('APPENDS',None),('APPEND',None)]

def extract(xs):return list(parse(ops(xs),nrows=1,ncircuits=1,width=2,expected_shots=4))
class Tests(unittest.TestCase):
    def test_round_trip(self):self.assertEqual(extract(fixture()),[(0,0,'Xz',{'01':3,'11':1})])
    def test_wrong_shots(self):
        xs=fixture();xs[13]=('BININT1',2)
        with self.assertRaises(FormatError):extract(xs)
    def test_unknown_opcode(self):
        xs=fixture();xs[12]=('REDUCE',None)
        with self.assertRaises(FormatError):extract(xs)
    def test_duplicate_key(self):
        xs=fixture();xs[14]=('SHORT_BINUNICODE','01')
        with self.assertRaises(FormatError):extract(xs)
    def test_incomplete(self):
        with self.assertRaises(FormatError):extract(fixture()[:-1])
if __name__=='__main__':unittest.main()
