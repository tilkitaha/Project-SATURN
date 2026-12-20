import unittest
from saturn import select
from geometry import screen,radius
import pandas as pd
import numpy as np
class Checks(unittest.TestCase):
    def test_radius(self):
        for seed in range(500):
            A=np.random.default_rng(seed).normal(size=(3,3))
            C=A@A.T
            s=np.sqrt(C.diagonal())
            r={'t_sigma_'+i:str(v) for i,v in zip('rtn',s)}
            for k,i,j in [('ct_r',0,1),('cn_r',0,2),('cn_t',1,2)]:
                r['t_'+k]=str(C[i,j]/s[i]/s[j])
            self.assertEqual(radius(r,'t'),int(np.ceil(np.sqrt(np.linalg.eigvalsh(C)[-1]))))
    def test_boundary(self):
        r={p+'_'+k:v for p in 'tc' for k,v in zip('sigma_r sigma_t sigma_n ct_r cn_r cn_t span'.split(),'1110001')}
        r.update({'relative_'+k+'_'+i:a for k,b in [('position',['14','50','0']),('velocity','010')] for i,a in zip('rtn',b)})
        self.assertEqual(screen(r),[1,0,0])
        r['relative_position_r']='14.000000000000000000001'
        self.assertEqual(screen(r),[1,1,0])
        r['t_cn_t']='1.1'
        self.assertRaises(ValueError,screen,r)
    def test_queue(self):
        for seed in range(100):
            rng=np.random.default_rng(seed)
            s=pd.Series(rng.normal(size=100))
            r=pd.Series(rng.normal(-6,1,100))
            mask=select(r,s,10)
            self.assertTrue(mask[r>=-6].all())
            self.assertEqual(mask.sum(),min(100,10+sum(r>=-6)))
    def test_audit(self):
        for h in [48,72]:
            t=pd.read_csv(f'replay{h}.csv')
            self.assertTrue(t.event_id.is_unique and t.lead_days.min()>=h/24)
            self.assertEqual(t.groupby('mission').fold.nunique().max(),1)
            for k in [1,2,5]:
                cols=[c+str(k) for c in ['latest','scaled','peak','trees']]
                self.assertTrue(t.loc[t.base,cols].all().all())
                self.assertEqual(t[cols].sum().nunique(),1)
if __name__=='__main__': unittest.main()
