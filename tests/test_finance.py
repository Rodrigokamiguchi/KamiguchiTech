import unittest
from services.finance import cents, totals
from types import SimpleNamespace
class FinanceTest(unittest.TestCase):
    def test_money(self):
        self.assertEqual(cents('35,10'),3510)
        for value in ['-1','NaN','1.001']:
            with self.assertRaises(ValueError): cents(value)
    def test_totals(self):
        rows=[SimpleNamespace(kind=k,cents=v) for k,v in [('Pagamento',12000),('Reembolso',2000),('Despesa',3000)]]
        self.assertEqual(totals(rows),(10000,3000,7000))
