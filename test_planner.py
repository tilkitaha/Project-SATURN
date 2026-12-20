import unittest
import numpy as np
from planner import (MU,R,END,closest,orbit,choose,evaluate,fuel,fixture,burn,rhs)


class PlannerTests(unittest.TestCase):
    def test_kepler(self):
        r=R+400000
        y=np.array([r,0.,0.,0.,np.sqrt(MU/r),0.])
        T=2*np.pi*np.sqrt(r**3/MU)
        path=orbit(y,T,density=0,j2=0)
        self.assertLess(np.linalg.norm(path(T)[:3]-y[:3]),.005)
        self.assertLess(np.linalg.norm(path(T/4)[:3]-[0,r,0]),.005)

    def test_drag(self):
        y=[R+400000,0.,0.,0.,7670.,0.]
        self.assertLess(rhs(0,y)[4],rhs(0,y,density=0)[4])

    def test_between_samples(self):
        def a(t): return np.array([15000*(t-12.345),t*0+25,t*0])
        def b(t): return np.zeros((3,len(t)))
        low,high,t=closest(a,b,end=60)
        self.assertTrue(low<=25<=high)
        self.assertLess(abs(t-12.345),.001)

    def test_fuel(self):
        self.assertEqual(fuel(0),0)
        self.assertEqual(fuel(-.02),fuel(.02))
        self.assertLess(fuel(.02),fuel(.04))
        self.assertRaises(ValueError,fuel,.01,isp=0)

    def test_secondary(self):
        y,objects=fixture()
        rows=evaluate(y,objects,grid=(0.,.02,-.02))
        self.assertIsNone(choose(rows[:2]))
        self.assertGreater(rows[1]['checks']['primary'][0],150)
        self.assertLess(rows[1]['checks']['secondary'][1],1)
        self.assertEqual(choose(rows)['dv'],-.02)
        self.assertRaises(ValueError,evaluate,y,{})

    def test_refine(self):
        y,objects=fixture()
        a=evaluate(y,objects,grid=(-.02,))[0]
        b=evaluate(y,objects,grid=(-.02,),step=30.,spacing=17.,tol=.005)[0]
        for name in objects:
            self.assertLess(abs(a['checks'][name][1]-b['checks'][name][1]),.12)
