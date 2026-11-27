"""Exercise the same pathfinder, time step, portals and collision code used by HTTP."""
import json,math,unittest
from unittest.mock import patch
import server as s,navigation
class Proving(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  s.init(':memory:');cls.p=s.player(s.auth({'username':'Navigator','password':'maritime-test-player','realm':2},True))
 def place(self,x,y):
  self.p.update(x=x,y=y,last=10,moving=False,saved=100);self.p.pop('path',None)
 def steps(self,n,dx=0,dy=0):
  for i in range(n):
   with patch.object(s.time,'monotonic',return_value=self.p['last']+.1):s.move(self.p,dx,dy)
 def test_crossings(self):
  decks=s.WORLD['bridges']+[s.CATALOG.village['crossing']]
  for d in decks:
   l=d.get('left',d.get('channelLeft'))-.5;r=d.get('right',d.get('channelRight'))+.5
   for start,finish in [(l,r),(r,l)]:
    with self.subTest(deck=d['x'],side=start):
     self.place(start,d['y']);s.navigate(self.p,dict(x=d['x'],y=d['y']));before=self.p['x']
     self.steps(1);self.assertLessEqual(abs(self.p['x']-before),navigation.WALK_SPEED*.101)
     self.steps(130);self.assertLess(abs(finish-self.p['x']),1.1);self.assertLess(abs(d['y']-self.p['y']),.01)
 def test_piers(self):
  self.assertEqual(len(s.WORLD['piers']),5)
  for q in s.WORLD['piers']:
   self.assertTrue(q['tiles'])
   self.assertTrue(all(s.walkable(x+.5,y+.5) and not s.water(x+.5,y+.5) for x,y in q['tiles']))
 def test_speed(self):
  for code,expected in [(4,.15),(23,.15),(14,1)]:
   x,y=next((i%s.W+.5,i//s.W+.5) for i,c in enumerate(s.T) if c==code and i%s.W>30 and s.T[i+1]==code and s.walkable(i%s.W+.5,i//s.W+.5) and s.walkable(i%s.W+1.1,i//s.W+.5))
   self.place(x,y);self.steps(1,1,0);self.assertAlmostEqual(self.p['x']-x,navigation.WALK_SPEED*.1*expected,places=6)
  i=s.T.index(22);self.assertFalse(s.walkable(i%s.W+.5,i//s.W+.5))
 def test_wayfinding(self):
  self.place(290.5,270.5);s.navigate(self.p,dict(x=294.5,y=270.5));self.steps(2);self.assertTrue(self.p['path'])
  self.steps(1,0,1);self.assertFalse(self.p.get('path'))
  for x in (None,False,float('nan'),999999):
   with self.assertRaises(s.APIError):s.navigate(self.p,dict(x=x,y=270))
 def test_gallery(self):
  q=s.WORLD['galleries'][0]
  for near,far in [('entrance','exit'),('exit','entrance')]:
   self.place(*q[near]);self.assertTrue(s.walkable(*q[near]));self.assertEqual(s.gallery(self.p)[0],q[far])
  self.place(290.5,270.5);self.assertIsNone(s.gallery(self.p))
 def test_royal_seats(self):
  self.assertEqual(sorted(q['realm'] for q in s.WORLD['royalSeats']),list(range(9)))
  for q in s.WORLD['royalSeats']:
   place=s.WORLD['places'][q['realm']*5];self.assertTrue(any(o['asset']==q['main'] and math.dist((o['x'],o['y']),(q['x'],q['y']))<5 for o in place['buildings']))
   self.assertTrue(any(math.dist((o['x'],o['y']),(q['x'],q['y']))<9 and o['asset']=='wall' for o in place['props']))
if __name__=='__main__':unittest.main(verbosity=2)
