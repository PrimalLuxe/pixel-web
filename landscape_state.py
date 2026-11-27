"""Persist appearance and a small shared environmental change through the authoritative server."""
import math
def setup(db,catalog):
    db.execute("CREATE TABLE IF NOT EXISTS dress (account_id INTEGER PRIMARY KEY,appearance TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS cleared_timber (feature TEXT PRIMARY KEY,account_id INTEGER NOT NULL,cleared_at INTEGER NOT NULL DEFAULT (strftime('%s','now')))")
    db.commit();catalog.removed={r[0] for r in db.execute('SELECT feature FROM cleared_timber')}
    catalog.nature_hits.cache_clear()
def appearance(db,uid):
    r=db.execute('SELECT appearance FROM dress WHERE account_id=?',(uid,)).fetchone();return r[0] if r else 'linen'
def dress(db,p,value,error):
    if value not in ('linen','cloak'):raise error('Choose an available outfit.')
    with db:db.execute('INSERT INTO dress(account_id,appearance) VALUES(?,?) ON CONFLICT(account_id) DO UPDATE SET appearance=excluded.appearance',(p['id'],value))
    p['appearance']=value
def nearby(catalog,p):
    x,y=p['x'],p['y'];best=None;distance=2.65
    for cy in range(int(y-distance)//64,int(y+distance)//64+1):
        for cx in range(int(x-distance)//64,int(x+distance)//64+1):
            for key,ax,ay in catalog.timber(cx,cy):
                d=math.hypot(ax-x,ay-y)
                if d<distance and key not in catalog.removed:best=key;distance=d
    return best
def clear(db,catalog,p,key,error,clear_chunks):
    if not isinstance(key,str) or len(key)>60:raise error('Invalid timber reference.')
    if key in catalog.removed:raise error('This timber has already been cleared.',409)
    if key!=nearby(catalog,p):raise error('Stand beside the fallen timber first.',403)
    with db:db.execute('INSERT INTO cleared_timber(feature,account_id) VALUES(?,?)',(key,p['id']))
    catalog.removed.add(key);catalog.nature_hits.cache_clear();clear_chunks()
