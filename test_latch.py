import unittest
from latch import Latch
class Tests(unittest.TestCase):
    def test_exact(self):
        l=Latch(':memory:')
        self.assertFalse(l.add('a','1','3','-6.00000000000000001'))
        self.assertTrue(l.add('b','1','2','-6'))
        self.assertFalse(l.add('c','1','1','-30'))
        self.assertEqual(l.events(),{'1'})
        self.assertRaises(ValueError,l.add,'b','1','2','-1')
        self.assertRaises(ValueError,l.add,'d','1','2','NaN')
        l.db.close()
