"""Scheduled transport between existing stops. SQLite deadlines persist across sessions and restarts."""
import math,time
def setup(db):
    db.execute('CREATE TABLE IF NOT EXISTS atlas_journeys (uid INTEGER PRIMARY KEY, destination INTEGER NOT NULL, arrival REAL NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS atlas_discovery (uid INTEGER NOT NULL,stop INTEGER NOT NULL,PRIMARY KEY(uid,stop))')
    db.commit()
def near(p,world):
    return next((s for s in world['places'] if abs(s['x']+.5-p['x'])<3 and abs(s['y']+.5-p['y'])<3),None)
def visit(db,p,world):
    stop=near(p,world)
    if stop and p.get('at_stop')!=stop['id']:
        db.execute('INSERT OR IGNORE INTO atlas_discovery VALUES(?,?)',(p['id'],stop['id']));db.commit()
    p['at_stop']=stop['id'] if stop else None
def journey(db,p):
    row=db.execute('SELECT destination,arrival FROM atlas_journeys WHERE uid=?',(p['id'],)).fetchone()
    return dict(destination=row[0],arrival=row[1]) if row else None
def arrive(db,p,world,landing):
    trip=journey(db,p)
    if not trip or trip['arrival']>time.time():return trip
    q=world['places'][trip['destination']];x,y=landing(q['x']+.5,q['y']+.5)
    with db:
        db.execute('UPDATE accounts SET x=?,y=? WHERE id=?',(x,y,p['id']))
        db.execute('DELETE FROM atlas_journeys WHERE uid=?',(p['id'],))
    p.update(x=x,y=y,moving=False,last=time.monotonic());return None
def choices(db,p,world):
    stop=near(p,world)
    if not stop:return []
    a=stop['id'];out=[]
    for r in world['services']:
        if a in (r['a'],r['b']):
            b=r['b'] if a==r['a'] else r['a'];out.append(dict(id=b,kind=r['kind'],seconds=r['seconds']))
    offered={q['id'] for q in out}
    for (b,) in db.execute('SELECT stop FROM atlas_discovery WHERE uid=? ORDER BY stop',(p['id'],)):
        if b!=a and b not in offered:out.append(dict(id=b,kind='return passage',seconds=12))
    return out
def board(db,p,world,destination,error):
    if type(destination) is not int:raise error('Choose a listed stop.')
    if journey(db,p):raise error('You already have a journey underway.',409)
    route=next((r for r in choices(db,p,world) if r['id']==destination),None)
    if not route:raise error('This service does not depart from your location.',403)
    with db:db.execute('INSERT INTO atlas_journeys VALUES(?,?,?)',(p['id'],destination,time.time()+route['seconds']))
    p['moving']=False
