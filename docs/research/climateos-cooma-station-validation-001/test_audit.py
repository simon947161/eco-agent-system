"""Synthetic edge cases, never presented as station evidence."""
import unittest
from collections import Counter
from audit import read, classify, coverage, common, rate


def fixture(day='20000229'):
    return [['X',day,k,v,'','','a',''] for k,v in
            [('TMIN','-10'),('TMAX','20'),('PRCP','0')]]


class Audit(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(read(fixture(),'X')[0]['200002'],1)
        for rows in [fixture('20010229'),fixture()*2,fixture('20191301')]:
            with self.assertRaises(ValueError):
                read(rows,'X')
        with self.assertRaises(ValueError):
            read(fixture(),'Y')

    def test_flags(self):
        for i,j,v in [(2,4,'T'),(2,5,'L'),(1,6,'Z'),(1,3,'-9999'),
                      (2,3,'-1'),(0,3,'21'),(2,2,'MDPR'),(2,4,'A')]:
            rows=fixture()
            rows[i][j]=v
            self.assertFalse(read(rows,'X')[0])
        for i in range(3):
            rows=fixture()
            rows.pop(i)
            self.assertFalse(read(rows,'X')[0])
        rows=fixture()
        rows[0][3]='nan'
        with self.assertRaises(ValueError):
            read(rows,'X')

    def test_calendar(self):
        days=Counter({str(y)+'01':31 for y in range(1979,2016)})
        days['200002']=28
        self.assertEqual(coverage(days)[0]['possible_tests'],1)
        self.assertFalse(coverage(days)[1][253]['complete'])
        days['200001']=30
        self.assertEqual(coverage(days)[0]['possible_tests'],0)

    def test_policy(self):
        self.assertEqual(classify(3,1,3,2,True)[2],False)
        self.assertEqual(classify(4,2,3,2,True)[2],False)
        self.assertEqual(classify(4,0,3,0,True),('STRUCTURAL_ZERO',False,None))
        self.assertEqual(classify(4,1,3,2,False),('OK',True,None))
        self.assertEqual(classify(4,None,3,2,True),('MISSING',None,None))
        self.assertEqual(common({1:False,2:None,3:True},{1:True,2:False}),[1])
        self.assertIsNone(rate(0,0))


if __name__=='__main__':
    unittest.main(verbosity=2)
