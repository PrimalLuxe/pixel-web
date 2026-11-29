"""Regression checks for the coastal extension and existing player saves."""
import tempfile,unittest
from pathlib import Path
import server as s
from scipy.ndimage import label
import numpy as np
class Coast(unittest.TestCase):
 def test_sound(self):
  grid=np.frombuffer(s.T,np.uint8).reshape(s.H,s.W)
  basin,_=label(np.isin(grid,[22,23,26]))
  self.assertGreater(basin[483,2580],0)
  self.assertIn(grid[420,2803],(8,9,16))
  self.assertEqual(basin[483,2580],basin[480,2830])
 def test_charted_trips(self):
  from math import dist
  services=[r for r in s.WORLD['services'] if 'course' in r]
  self.assertEqual(len(services),3)
  for r in services:
   for origin,dest in ((r['a'],r['b']),(r['b'],r['a'])):
    trip=dict(origin=origin,destination=dest,arrival=1000)
    prev=None
    for n in range(101):
     pos=s.transit.sailing(trip,s.WORLD,1000-r['seconds']+r['seconds']*n/100)
     xy=pos['x'],pos['y']
     self.assertIn(s.T[int(xy[1])*s.W+int(xy[0])],(22,23))
     if prev:self.assertLessEqual(dist(prev,xy),6.01*r['seconds']/100)
     prev=xy
 def test_pier_stop(self):
  self.assertEqual(s.transit.near(dict(x=2569.5,y=481.5),s.WORLD)['id'],10)
  self.assertIsNone(s.transit.near(dict(x=2576.5,y=482.5),s.WORLD))
 def test_dock_services(self):
  routes=s.transit.choices(None,dict(id=1,x=2569.5,y=481.5),s.WORLD)
  self.assertTrue(routes)
  self.assertEqual({r['kind'] for r in routes},{'ferry'})
 def test_legacy_save(self):
  with tempfile.TemporaryDirectory() as folder:
   s.init(str(Path(folder)/'saves.sqlite'))
   try:
    token=s.auth(dict(username='SavedPilot',password='test-local-coastal',realm=2),True)
    s.DB.execute('UPDATE accounts SET x=2771.5,y=435.5');s.DB.commit()
    player=s.player(token)
    self.assertTrue(s.walkable(player['x'],player['y']))
    self.assertEqual(s.DB.execute('SELECT COUNT(*) FROM accounts').fetchone()[0],1)
   finally:s.DB.close()
if __name__=='__main__':unittest.main(verbosity=2)
