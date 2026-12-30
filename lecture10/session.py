"""Pacing, navigation and publication metadata. Each time is in minutes."""
import re
from copy import deepcopy
from content import slides as records, MODES, QUIZ
from teaching import NUM, NAME, TITLE, COVER, SUBJECT, BLOCKS, RESTART

FOOTER = f'MH6003 / CRYPTOGRAPHY / LECTURE {NUM} / DIGITAL SIGNATURES AND KEY GENERATION'
slides = deepcopy(records)
SESSION_PLAN = []
MAIN_COUNT = next(i for i, s in enumerate(slides) if s['section'] == 'APPENDIX')
pauses = [i for i, s in enumerate(slides) if s['kind']=='break']
assert len(pauses)==2
start = 0

def allocate(block):
    """Assign 60 minutes in half-minute slots, preserving longer calculation pauses."""
    for s in block:
        if s['title'].startswith('Exercise '):
            match = re.search(r'(\d+) minutes', s['take'])
            if match:
                s['minutes'] = int(match.group(1))
    fixed = {i for i,s in enumerate(block) if s['title'].startswith('Exercise ')}
    weights = [max(0.5, float(s['minutes'])) for s in block]
    reserved = sum(weights[i] for i in fixed)
    scale = (60-reserved)/(sum(weights)-reserved)
    exact = [2*v if i in fixed else 2*v*scale for i,v in enumerate(weights)]
    slots = [max(1, int(v)) for v in exact]
    while sum(slots)<120:
        k=max((i for i in range(len(block)) if i not in fixed),key=lambda i:exact[i]-slots[i])
        slots[k]+=1
    while sum(slots)>120:
        k=max((i for i in range(len(block)) if slots[i]>1 and i not in fixed),key=lambda i:slots[i]-exact[i])
        slots[k]-=1
    for s,t in zip(block,slots):
        s['minutes']=t/2

for i, stop in enumerate(pauses+[MAIN_COUNT]):
    allocate(slides[start:stop])
    SESSION_PLAN.append(dict(kind='teaching', start=['18:30','19:45','21:00'][i],
                             end=['19:30','20:45','22:00'][i], minutes=60,
                             label=BLOCKS[i],slides=[start+1,stop]))
    if i<2:
        until=['19:45','21:00'][i]
        slides[stop].update(section=f'BREAK 0{i+1}', minutes=15,
                            title='15-minute break', blocks=[('p',f'We resume at {until}.'),('p',RESTART[i])],
                            notes=RESTART[i], take='',mode='',sub='')
        SESSION_PLAN.append(dict(kind='break',start=['19:30','20:45'][i],end=until,
                                 minutes=15,label=f'Break {i+1}',slides=[stop+1,stop+1]))
    start=stop+1
for s in slides[MAIN_COUNT:]:
    s['minutes']=0
