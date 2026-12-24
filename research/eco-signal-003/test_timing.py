import unittest
from timing import match


class Pairing(unittest.TestCase):
    def test_threshold(self):
        self.assertEqual(match([(0,1)],[(0,.5)]),[(.5,0,.5)])
        self.assertFalse(match([(0,1)],[(0,.49)]))

    def test_one_to_one(self):
        self.assertEqual(match([(0,1)],[(0,.7),(0,1)]),[(1,0,0)])
        self.assertEqual(len(match([(0,1),(1,2)],[(0,2)])),1)

    def test_empty(self):
        self.assertFalse(match([],[(0,1)]))
        self.assertFalse(match([(0,1)],[]))
