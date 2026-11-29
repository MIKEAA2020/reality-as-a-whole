"""Finite checks on shared numerical outputs, not a replay of simulations."""
import csv
import unittest
from verification.fischer_shared_tn_benchmark import SRC,build,verify_inputs

class SharedTNTests(unittest.TestCase):
    def test_hashes_and_documented_h_mapping(self):verify_inputs()
    def test_counts_and_expected_columns(self):
        expected={51:104,71:104,91:74}
        for n,count in expected.items():
            with (SRC/f'{n}q_h600_s1500.csv').open(newline='') as f:r=list(csv.DictReader(f))
            self.assertEqual(len(r),count)
            self.assertTrue({'type','b','h','steps','bdim','cutoff','val'}<=r[0].keys())
    def test_matching_is_unique_and_correct_time_and_h(self):
        r=build();self.assertEqual(len(r),12)
        for x in r:
            self.assertEqual(x['steps'],(x['qubits']-1)//2)
            self.assertAlmostEqual(float(x['h_paper'])*2,float(x['h_stored']))
            self.assertEqual((x['heisenberg_bdim'],x['schroedinger_bdim']),(600,1500))
    def test_three_71q_values_at_paper_h_point_05(self):
        x=next(x for x in build() if x['qubits']==71 and x['h_stored']=='0.1')
        self.assertAlmostEqual(float(x['exact_dual_unitary']),.8392115601324764,places=13)
        self.assertAlmostEqual(float(x['heisenberg_val']),.8392116393003399,places=13)
        self.assertAlmostEqual(float(x['schroedinger_val']),.982240083464493,places=13)
    def test_precomputed_h_simulation_close_in_this_finite_table(self):
        for x in build():self.assertLess(abs(float(x['heisenberg_minus_exact'])),.0002)
    def test_noisy_91q_h01_does_not_contain_final_t45(self):
        with (SRC/'91q_h600_s1500.csv').open(newline='') as f:rows=list(csv.DictReader(f))
        subset=[r for r in rows if r['type']=='heisenberg_noisy' and r['h']=='0.1' and r['b']=='0.7854']
        self.assertEqual([int(r['steps']) for r in subset],[0,9,18,27,36])

if __name__=='__main__':unittest.main()
