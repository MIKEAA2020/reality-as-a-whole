import math,unittest
from verification.fischer_71q_candidate_estimates import decoded_mean,summarize,percentile
from verification.fischer_ic_crosscheck import decode,ic_dict,Tokens,FormatError
class Tests(unittest.TestCase):
 def test_decode_bit_order_and_basis_case(self):
  self.assertEqual(decode('Xzy',[2,0,5]),'010')
  with self.assertRaises(FormatError):decode('X',[0])
 def test_corrected_bit_and_reverse(self):
  k='0'*70+'1';self.assertEqual(decoded_mean('X'*71,{k:1024},0),-1)
  self.assertEqual(decoded_mean('x'+'X'*70,{k:1024},0),1)
 def test_probability_weight_and_uncertainty(self):
  r=summarize([(True,1.0),(False,0.0)],p=.8,shots=1024)
  self.assertAlmostEqual(r['mean'],.625);self.assertAlmostEqual(r['cluster_se'],.625)
  self.assertAlmostEqual(r['s37_se'],math.sqrt(.78125/4))
  self.assertAlmostEqual(r['conditional_x_mean'],1)
 def test_tem_residual_identity_with_nonzero_side_terms(self):
  u,n,e,c,dexp,dmodel=.4,.5,.9,1.7,.08,.03
  eta=e-(c*n+dmodel);m=c*u+dexp
  self.assertAlmostEqual((m-e)/e-(u-n)/n,(dexp-(u/n)*(dmodel+eta))/e)
  self.assertNotAlmostEqual((m-e)/e,(u-n)/n)
 def test_percentile(self):self.assertEqual(percentile([0,10],.25),2.5)
 def test_ic_tuple_counts(self):
  class O:
   def __init__(self,n):self.name=n
  items=[('EMPTY_DICT',None),('MARK',None),('MARK',None),('BININT1',2),('BININT1',1),('TUPLE',None),('BININT1',4),('SETITEMS',None),('APPEND',None)]
  token=Tokens((O(n),v,i) for i,(n,v) in enumerate(items));self.assertEqual(ic_dict(token,width=2),[([2,1],4)]);self.assertEqual(token.expect('APPEND'),None)
if __name__=='__main__':unittest.main()
