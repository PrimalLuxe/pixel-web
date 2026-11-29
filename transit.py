"""Scheduled transport between existing stops. SQLite deadlines persist across sessions and restarts."""
import math,time
def setup(db):
    db.execute('CREATE TABLE IF NOT EXISTS atlas_journeys (uid INTEGER PRIMARY KEY, destination INTEGER NOT NULL, arrival REAL NOT NULL)')
    if 'origin' not in {r[1] for r in db.execute('PRAGMA table_info(atlas_journeys)')}:
        db.execute('ALTER TABLE atlas_journeys ADD COLUMN origin INTEGER')
    db.execute('CREATE TABLE IF NOT EXISTS atlas_discovery (uid INTEGER NOT NULL,stop INTEGER NOT NULL,PRIMARY KEY(uid,stop))')
    db.commit()
def near(p,world):
    stop=next((s for s in world['places'] if abs(s['x']+.5-p['x'])<3 and abs(s['y']+.5-p['y'])<3),None)
    if stop:return stop
    tile=[math.floor(p['x']),math.floor(p['y'])]
    for pier in world.get('piers',[]):
        if tile in pier['tiles']:return world['places'][pier['site']]
    return None
def visit(db,p,world):
    stop=near(p,world)
    if stop and p.get('at_stop')!=stop['id']:
        db.execute('INSERT OR IGNORE INTO atlas_discovery VALUES(?,?)',(p['id'],stop['id']));db.commit()
    p['at_stop']=stop['id'] if stop else None
def journey(db,p):
    row=db.execute('SELECT destination,arrival,origin FROM atlas_journeys WHERE uid=?',(p['id'],)).fetchone()
    return dict(destination=row[0],arrival=row[1],origin=row[2]) if row else None
def arrive(db,p,world,landing):
    trip=journey(db,p)
    if not trip or trip['arrival']>time.time():return trip
    q=world['places'][trip['destination']]
    vessel=sailing(trip,world,time.time())
    if vessel:
        pier=next(pier for pier in world['piers'] if pier['site']==q['id'])
        tile=min(pier['tiles'],key=lambda cell:math.dist(cell,(vessel['x'],vessel['y'])))
        x,y=landing(tile[0]+.5,tile[1]+.5)
    else:x,y=landing(q['x']+.5,q['y']+.5)
    with db:
        db.execute('UPDATE accounts SET x=?,y=? WHERE id=?',(x,y,p['id']))
        db.execute('DELETE FROM atlas_journeys WHERE uid=?',(p['id'],))
    p.update(x=x,y=y,moving=False,last=time.monotonic());return None
def choices(db,p,world):
    stop=near(p,world)
    if not stop:return []
    a=stop['id'];out=[]
    at_dock=abs(stop['x']+.5-p['x'])>=3 or abs(stop['y']+.5-p['y'])>=3
    for r in world['services']:
        if a in (r['a'],r['b']) and (not at_dock or r['kind']=='ferry'):
            b=r['b'] if a==r['a'] else r['a'];out.append(dict(id=b,kind=r['kind'],seconds=r['seconds']))
    if at_dock:return out
    offered={q['id'] for q in out}
    for (b,) in db.execute('SELECT stop FROM atlas_discovery WHERE uid=? ORDER BY stop',(p['id'],)):
        if b!=a and b not in offered:out.append(dict(id=b,kind='return passage',seconds=12))
    return out
def board(db,p,world,destination,error):
    if type(destination) is not int:raise error('Choose a listed stop.')
    if journey(db,p):raise error('You already have a journey underway.',409)
    route=next((r for r in choices(db,p,world) if r['id']==destination),None)
    if not route:raise error('This service does not depart from your location.',403)
    with db:db.execute('INSERT INTO atlas_journeys(uid,destination,arrival,origin) VALUES(?,?,?,?)',(p['id'],destination,time.time()+route['seconds'],near(p,world)['id']))
    p['moving']=False

def sailing(trip,world,now):
    if not trip or trip['origin'] is None:return None
    for service in world['services']:
        if 'course' not in service:continue
        ports=(service['a'],service['b'])
        if (trip['origin'],trip['destination'])==ports:course=service['course']
        elif (trip['destination'],trip['origin'])==ports:course=service['course'][::-1]
        else:continue
        lengths=[math.dist(a,b) for a,b in zip(course,course[1:])]
        fraction=max(0,min(1,1-(trip['arrival']-now)/service['seconds']))
        remaining=fraction*sum(lengths)
        for i,length in enumerate(lengths):
            if remaining<=length or i==len(lengths)-1:
                a,b=course[i:i+2];t=min(1,remaining/length)
                return dict(x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t,
                            heading=-1 if b[0]<a[0] else 1)
            remaining-=length
    return None
