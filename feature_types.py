"""Stable identifiers and affordances for the simulation. Phase 1 implements exploration and timber clearance."""
TREES=set('oak linden birch pine fir maple blossom willow orchard copper sapling copse'.split())
ROCK=set('outcrop quarryspur boulder crag rockwall rockface westpeak twinpeak greycrest icecrest frostcrest pg-ore pg-boulder'.split())
BUILDINGS=set('inn cottage gable manor herbalist stable shed store smithy barn dairy thatch longhouse hall foresterhouse gatehouse barbican fortgate watch outpost tower pg-quaygate pg-cottage pg-lighthouse pg-fishmarket pg-inn pg-mine pg-forge pg-smelter pg-foundry'.split())
BRIDGES=set('footbridge log-span timber-span mason-span garden-span shield-span lake-pier pg-pier pg-rail'.split())
def kind(key):
    if key in TREES:return 'woodland'
    if key in ROCK:return 'stone'
    if key in BUILDINGS:return 'building'
    if key in BRIDGES:return 'crossing'
    if key=='log':return 'fallen timber'
    return None
def identity(o):
    group=kind(o['asset'])
    if group is None:return None
    return o.get('featureId') or f"{o['asset']}/{round(o['x']*100)}/{round(o['y']*100)}"
CAPABILITIES={'woodland':['wood resource'],'stone':['stone resource'],'building':['ownership','interior','storage'],'crossing':['transport infrastructure'],'fallen timber':['environmental clearance'],'field':['cultivation'],'water':['fishing','water transport']}
