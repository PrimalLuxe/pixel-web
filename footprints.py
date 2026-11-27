"""Authoritative foot rectangles shared by generation, server queries and release validation."""
def rectangles(o):
    if 'foot' not in o:return []
    x,y=o['x'],o['y'];w,d=o['foot']
    if o['asset'] in ('barbican','fortgate','pg-quaygate'):
        # Both complete front-facing gate sprites have a painted opening at their centre.
        gap=o['width']*(.224 if o['asset']=='barbican' else .27)
        return [(x-w/2,y-d,x-gap/2,y),(x+gap/2,y-d,x+w/2,y)]
    return [(x-w/2,y-d,x+w/2,y)]
