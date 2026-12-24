import sys, unittest, csv, io, json
from collections import Counter
from statistics import quantiles
from pathlib import Path
import adapter as a

repo = sys.argv.pop() if len(sys.argv)>1 and not sys.argv[-1].startswith('-') else '.'


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=a.inputs(repo)
        cls.data=a.adapt(cls.raw)

    def test_fail_closed(self):
        for name in a.HASH:
            with self.assertRaises(ValueError):
                a.adapt({**self.raw,name:self.raw[name]+' '})
        for field,value in [('site','Cooma'),('month','1979-13'),('phase','test'),
                            ('P_mm','-1'),('T_C','nan'),('SILO_mm',''),('valid_days','30'),
                            ('base_n','35'),('vintage','era2.json'),('eligible','True'),
                            ('hot','False'),('SILO_n','0'),('P10','0'),('schema','2'),
                            ('T_F','22')]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                rows=list(csv.DictReader(io.StringIO(self.raw['monthly.csv'])))
                rows[0][field]=value
                a.validate(rows,self.data['sources'])
        for key in ['license','utc','cell','sha256','url']:
            manifest=json.loads(self.raw['manifest.json'])
            del manifest['era1.json'][key]
            with self.assertRaises(ValueError):
                a.validate(self.data['rows'],manifest)
        rows=list(csv.DictReader(io.StringIO(self.raw['monthly.csv'])))
        with self.assertRaises(ValueError):
            a.validate(rows[:-1],self.data['sources'])
        rows[1]=rows[0].copy()
        with self.assertRaises(ValueError):
            a.validate(rows,self.data['sources'])

    def test_policy(self):
        self.assertEqual(a.classify(2,3,2,3,True),('OK',False,False,False,False))
        self.assertEqual(a.classify(5,0,2,0,True),('STRUCTURAL_ZERO',True,False,False,None))
        self.assertEqual(a.classify(None,2,2,3,True),('MISSING',None,None,None,None))
        self.assertEqual(a.classify(5,2,2,3,False),('OK',True,True,True,None))

    def test_reconciliation(self):
        rows=self.data['rows']
        self.assertEqual(len(rows),2208)
        self.assertEqual(sum(r['eligible'] for r in rows),480)
        self.assertEqual(sum(r['joint'] and not r['eligible'] for r in rows),36)
        expected=[(24,8,1,9,2.5),(14,11,3,11,5),(14,10,2,8,4.17),(18,12,4,9,6.67)]
        events=set()
        cross=Counter()
        sensitive=set()
        for i,name in enumerate(a.SITES):
            local=[r for r in rows if r['site']==name]
            h=d=j=diff=0
            for k in range(12):
                same=local[k::12]
                for key,limit,q in [('T_C','T90',8),('P_mm','P10',0),('SILO_mm','SILO_P10',0)]:
                    threshold=quantiles([r[key] for r in same[:36]],n=10,method='inclusive')[q]
                    for r in same:
                        self.assertAlmostEqual(threshold,r[limit],places=10)
                for r in same[36:]:
                    hot=r['T_C']>r['T90']
                    dry=r['P_mm']<r['P10']
                    silo=r['SILO_mm']<r['SILO_P10']
                    self.assertEqual([r[f] for f in a.FLAGS],[True,hot,dry,hot and dry,hot and dry,silo])
                    h+=hot
                    d+=dry
                    j+=hot and dry
                    diff+=dry!=silo
                    cross[dry,silo]+=1
                    if hot and dry:
                        events.add((r['month'],i))
                        if not silo:
                            sensitive.add((r['month'],i))
            st=self.data['stats'][i]
            self.assertEqual((h,d,j,diff),expected[i][:4])
            self.assertEqual([st[x] for x in ('eligible','hot','dry','joint','disagree')],[120,h,d,j,diff])
            self.assertAlmostEqual(st['joint_rate'],j/120)
            self.assertEqual([round(x*100,2) for x in st['interval']],[0,expected[i][-1]])
        self.assertEqual(events,{('2018-04',3),('2018-10',1),('2018-10',2),('2019-10',3),
                                 ('2019-12',0),('2019-12',1),('2019-12',3),
                                 ('2023-09',1),('2023-09',2),('2023-09',3)})
        self.assertEqual(sensitive,{('2018-10',1),('2018-10',2),('2019-12',1)})
        self.assertEqual(cross,{(True,True):24,(True,False):17,(False,True):20,(False,False):419})
        r=rows[2*552+491]
        self.assertAlmostEqual(r['P_mm']-r['P10'],.45)
        self.assertFalse(r['joint'])

    def test_determinism(self):
        self.assertEqual(a.build(repo),Path('index.html').read_bytes())


if __name__=='__main__':
    unittest.main(verbosity=2)
