"""Short local routes over authoritative terrain. Diagonals and fractional endpoints use swept feet."""
import heapq,math
WALK_SPEED=104/32
RUN_SPEED=156/32
WATER_SPEED=.15
def route(start,end,clear,cost):
    def visible(a,b):
        steps=max(1,math.ceil(math.dist(a,b)/.18))
        return all(clear(a[0]+(b[0]-a[0])*i/steps,a[1]+(b[1]-a[1])*i/steps) for i in range(1,steps+1))
    if math.dist(start,end)>85 or not clear(*end):return []
    if math.dist(start,end)<.1:return [end]
    grid=lambda p:(int(p[0]),int(p[1]))
    center=lambda p:(p[0]+.5,p[1]+.5)
    first,last=grid(start),grid(end)
    if not visible(start,center(first)):return [end] if visible(start,end) else []
    todo=[(0,0,first)];parent={first:None};dist={first:0};known={}
    while todo and len(parent)<5200:
        _,g,p=heapq.heappop(todo)
        if g!=dist[p]:continue
        if p==last:
            if not visible(center(p),end):return []
            points=[end]
            while p is not None:
                points.append(center(p));p=parent[p]
            return list(reversed(points))
        for dx,dy in ((0,-1),(1,0),(0,1),(-1,0),(1,1),(1,-1),(-1,-1),(-1,1)):
            q=p[0]+dx,p[1]+dy
            if abs(q[0]-first[0])+abs(q[1]-first[1])>135:continue
            if q not in known:known[q]=clear(*center(q))
            if not known[q]:continue
            v=g+math.hypot(dx,dy)*cost(*center(q))
            if v>=dist.get(q,float('inf')) or not visible(center(p),center(q)):continue
            parent[q]=p;dist[q]=v;heapq.heappush(todo,(v+math.dist(q,last),v,q))
    return []
def bridge_route(start,bridge,clear,cost):
    y=bridge['y'];left=bridge.get('left',bridge.get('channelLeft'))-1.5;right=bridge.get('right',bridge.get('channelRight'))+1.5
    a,b=(left,right) if start[0]<=bridge['x'] else (right,left)
    approach=route(start,(a,y),clear,cost)
    if not approach:return []
    steps=math.ceil(abs(a-b)*6)
    if not all(clear(a+(b-a)*i/steps,y) for i in range(steps+1)):return []
    return approach+[(b,y)]
