import unittest
import numpy as np
from src.data import load,split,DAY
from src.features import from_row,rule
from src.train import models,arrays,parameters
from src.predict import probability,results

class ChessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games,_=load()
        cls.train,cls.test=split(cls.games)
    def test_no_draws(self):
        self.assertEqual(set(r['winner'] for r in self.games),{'white','black'})
    def test_unique(self):
        self.assertEqual(len(self.games),len(set(r['id'] for r in self.games)))
    def test_time(self):
        self.assertLess(max(r['last_move_at'] for r in self.train)+DAY,self.test[0]['created_at'])
    def test_no_leak(self):
        row=self.games[0]
        x=from_row(row)
        self.assertEqual(x,from_row(dict(row,moves='',turns=999,winner='draw',
            victory_status='mate',opening_name='x',last_move_at=0)))
        self.assertEqual(len(x),6)
    def test_tie(self):
        self.assertEqual(rule([1400,1400]),1)
    def test_export(self):
        X,y=arrays(self.train)
        for model in models().values():
            model.fit(X[:1000],y[:1000])
            params=parameters(model)
            np.testing.assert_allclose(model.predict_proba(X[:80])[:,1],
                    [probability(x,params) for x in X[:80]],atol=1e-10)
    def test_saved_results(self):
        d=results()
        X,y=arrays(self.test)
        pred=[int(probability(x,d['params'])>0.5) for x in X]
        self.assertEqual(sum(y==pred),d['final']['model']['correct'])
        self.assertEqual(sum(y==[rule(x) for x in X]),d['final']['rule']['correct'])

if __name__=='__main__':
    unittest.main()
