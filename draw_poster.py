"""Build-time Pillow renderer. No rendering dependencies are used at grade time."""
from pathlib import Path
from datetime import datetime, timezone
import json
import math
from PIL import Image, ImageDraw, ImageFont
from news_data import STORIES, EXCLUDED, EVIDENCE, WINDOW_START_UTC, CUTOFF_UTC

ROOT = Path(__file__).resolve().parent
P = dict(window_start_utc=WINDOW_START_UTC, cutoff_utc=CUTOFF_UTC)
RECORDS = {
    str(idx): dict(timestamp=feed_timestamp, first_published=first_published,
                   source=source, url=url)
    for idx, (feed_timestamp, first_published, _, _, source, url) in EVIDENCE.items()
}
RECHECK = {'selected': {
    str(idx): dict(earliest_verified_report=earliest_verified_report,
                   event_time_utc=event_time_utc)
    for idx, (_, _, earliest_verified_report, event_time_utc, _, _) in EVIDENCE.items()
}}
def dt(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00'))
start, cutoff = dt(P['window_start_utc']), dt(P['cutoff_utc'])
assert len(STORIES) == 50
assert len({r[0] for r in STORIES}) == 50
assert len({r[3] for r in STORIES}) == 7
assert len({r[4] for r in STORIES}) == 20
assert not {112, 115, 117, 28, 45, 135, 136, 51, 67, 185} & {r[0] for r in STORIES}
for row in STORIES:
    evidence = RECORDS[str(row[0])]
    assert start <= dt(evidence['timestamp']) <= cutoff
    assert start <= dt(evidence['first_published']) <= cutoff
    recheck = RECHECK['selected'][str(row[0])]
    assert start <= dt(recheck['earliest_verified_report']) <= cutoff
    if recheck.get('event_time_utc'):
        assert start <= dt(recheck['event_time_utc']) <= cutoff
for idx, _ in EXCLUDED:
    assert dt(RECORDS[str(idx)]['first_published']) < start

NAVY = '#102C3C'
INK = '#142D3B'
PAPER = '#F4F0E6'
WHITE = '#FFFFFF'
TEAL = '#126C69'
ORANGE = '#DC6239'
GOLD = '#E6B452'
LINE = '#C6CEC9'
MUTED = '#3F535C'
S = 3
im = Image.new('RGB', (1024*S, 1024*S), PAPER)
d = ImageDraw.Draw(im)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, round(n*S))
def box(xy, fill, outline=None, width=1):
    d.rectangle(tuple(round(a*S) for a in xy), fill, outline, width=round(width*S))
def line(xy, fill=INK, width=1):
    d.line(tuple(round(a*S) for a in xy), fill, width=round(width*S))
def poly(points, fill, outline=None):
    d.polygon([(round(x*S),round(y*S)) for x,y in points], fill, outline)
def ellipse(xy, fill, outline=None, width=1):
    d.ellipse(tuple(round(a*S) for a in xy), fill, outline, width=round(width*S))
def text(x, y, value, size=12, fill=INK, bold=False):
    d.text((round(x*S),round(y*S)), str(value), font=font(size,bold), fill=fill, stroke_width=0)
def length(value, size, bold=False):
    return d.textlength(str(value), font=font(size,bold))/S
def fit(x,y,value,width,size=12,minsize=9,fill=INK,bold=False):
    while length(value,size,bold)>width and size>minsize:
        size-=0.2
    assert length(value,size,bold)<=width+1, (value,width,size)
    text(x,y,value,size,fill,bold)
def wrap(value, width, size, bold=False):
    rows=[]
    for para in value.split('\n'):
        words=para.split(); row=''
        for word in words:
            candidate=(row+' '+word).strip()
            if length(candidate,size,bold)>width and row:
                rows.append(row); row=word
            else:row=candidate
        rows.append(row)
    return rows
def paragraph(x,y,value,width,size=12,leading=15,bold=False,fill=INK,maxlines=None):
    rows=wrap(value,width,size,bold)
    if maxlines is not None:
        assert len(rows)<=maxlines, (value,len(rows),maxlines)
    for j,row in enumerate(rows):text(x,y+j*leading,row,size,fill,bold)
    return y+len(rows)*leading

short_region={'Middle East':'ME','Africa':'AF','Europe':'EU','North America':'NA','Latin America':'LA','Asia-Pacific':'AP','South Asia':'SA'}
confirmed={24:'BBC + AJ',111:'BBC + AJ',109:'BBC + AJ'}
def outlet(idx):return {'Al Jazeera':'AJ','BBC':'BBC','USGS':'USGS'}[RECORDS[str(idx)]['source']]
def status(idx,full=False):
    if idx in confirmed:return ('CONFIRMED ' if full else 'C·')+confirmed[idx]
    return ('REPORTED ' if full else 'R·')+outlet(idx)

# Masthead: the date remains the strongest text at reduced sizes.
box((0,0,1024,115),NAVY)
text(20,9,'THE WORLD / EARLY EDITION',12,GOLD,True)
text(20,27,'FRIDAY 27 NOVEMBER 2026',35,WHITE,True)
regions=len({r[3] for r in STORIES}); fields=len({r[4] for r in STORIES})
text(22,71,f'{len(STORIES)} STORIES  ·  {regions} REGIONS  ·  {fields} FIELDS',13,GOLD,True)
text(22,93,'Gulf insecurity, a Kenyan fight for justice, a delayed return to civilian rule.',15,WHITE)

# Two UTC dates are shown so the midnight boundary cannot be mistaken.
text(20,120,'REPORTING CLOCK / UTC',10,INK,True)
text(20,134,'26 NOV',10,INK,True)
x0,x1=86,657
box((x0,141,x1,145),'#DCE0DA')
box((x0+(x1-x0)*10/24,141,x1,145),TEAL)
for hour in (0,6,12,18,24):
    x=x0+(x1-x0)*hour/24
    line((x,139,x,147),MUTED)
    text(x-8,149,f'{hour:02}:00',8.2,MUTED)
text(295,120,'Colour begins at 26 Nov 10:00; pins = lead feed times',8.5,MUTED)
text(702,120,'27 NOV · TO '+cutoff.strftime('%H:%M')+' ONLY',10,TEAL,True)
box((704,141,1000,145),'#DCE0DA')
box((704,137,707,149),ORANGE)
for hour in (0,6,12,18,24):
    x=704+296*hour/24
    text(x-6,149,f'{hour:02}',8.2,MUTED)
text(792,132,'Rest of UTC day has not elapsed',8.3,MUTED)
for story_no,row in enumerate(STORIES[:3],1):
    t=dt(RECORDS[str(row[0])]['timestamp'])
    fraction=(t.hour+t.minute/60)/24
    x=x0+(x1-x0)*fraction if t.date()==start.date() else 704+296*fraction
    ellipse((x-7,134,x+7,148),ORANGE)
    text(x-3.3,134.5,story_no,9,WHITE,True)

def gulf_scene(x,y,w,h):
    box((x,y,x+w,y+h),'#DFEBE6')
    poly([(x,y+8),(x+w*.3,y+4),(x+w*.58,y+30),(x+w*.48,y+h),(x,y+h)],'#BECCAE')
    poly([(x+w*.72,y),(x+w,y),(x+w,y+h),(x+w*.83,y+h),(x+w*.61,y+27)],'#BECCAE')
    poly([(x+w*.35,y+5),(x+w*.59,y+20),(x+w*.67,y+50),(x+w*.55,y+h),(x+w*.46,y+38)],'#83B5B6')
    ellipse((x+125,y+24,x+141,y+40),ORANGE)
    text(x+145,y+24,'KUWAIT',10,INK,True)
    for a in [28,64]:
        ellipse((x+a,y+35,x+a+25,y+60),NAVY)
        ellipse((x+a-4,y+32,x+a+29,y+49),GOLD)
        box((x+a-6,y+45,x+a+31,y+50),GOLD)
    text(x+200,y+50,'GULF',9,TEAL,True)
def justice_scene(x,y,w,h):
    box((x,y,x+w,y+h),'#DFEBE6')
    poly([(x+23,y+4),(x+58,y+2),(x+78,y+19),(x+67,y+36),(x+58,y+61),(x+43,y+67),(x+37,y+47),(x+22,y+36),(x+11,y+18)],TEAL)
    ellipse((x+60,y+28,x+68,y+36),GOLD)
    line((x+108,y+12,x+108,y+56),NAVY,3)
    line((x+85,y+23,x+131,y+23),NAVY,3)
    poly([(x+87,y+24),(x+78,y+44),(x+96,y+44)],TEAL)
    poly([(x+129,y+24),(x+120,y+44),(x+138,y+44)],TEAL)
    box((x+95,y+55,x+121,y+59),NAVY)
    text(x+150,y+9,'FIRST INTERVIEW',13,TEAL,True)
    text(x+150,y+32,'LAMU / KENYA',15,TEAL,True)
def ballot_scene(x,y,w,h):
    box((x,y,x+w,y+h),'#DFEBE6')
    box((x+18,y+27,x+85,y+66),NAVY)
    box((x+28,y+23,x+76,y+29),TEAL)
    poly([(x+44,y+4),(x+76,y+12),(x+67,y+40),(x+35,y+31)],WHITE)
    line((x+47,y+19,x+53,y+26,x+66,y+16),TEAL,3)
    text(x+110,y+3,'DEC 2026',14,MUTED,True)
    line((x+108,y+17,x+204,y+17),ORANGE,2)
    text(x+110,y+23,'→ NOV 2028',24,ORANGE,True)
    text(x+110,y+53,'ELECTION POSTPONED',9,INK,True)

lead_titles=['Kuwait strike kills\ntwo Italians','Kenyan recounts\nwrongful conviction','Guinea-Bissau\ndelays vote to 2028']
for j,row in enumerate(STORIES[:3]):
    idx,headline,summary,region,field,lat,lon=row
    x=20+j*332; y=173; w=320
    box((x,y,x+w,384),WHITE)
    box((x,y,x+w,y+4),[ORANGE,TEAL,GOLD][j])
    [gulf_scene,justice_scene,ballot_scene][j](x+10,y+12,300,68)
    text(x+12,y+84,f'0{j+1} / {region.upper()} · {field.upper()}',9.6,TEAL,True)
    paragraph(x+11,y+101,lead_titles[j],300,24,27,True,maxlines=2)
    paragraph(x+12,y+159,summary,295,11.5,14,maxlines=3)
    fit(x+12,y+202,status(idx,True),290,9.2,9,TEAL,True)

def icon(kind,x,y,col):
    if kind in ('Economy','Energy','Technology'):
        for n in range(3):box((x+n*6,y+16-n*4,x+4+n*6,y+23),col)
        line((x-1,y+23,x+19,y+23),col)
    elif kind in ('Law','Rights'):
        line((x+9,y+1,x+9,y+23),col,2)
        line((x,y+6,x+19,y+6),col,2)
        poly([(x,y+7),(x-3,y+17),(x+5,y+17)],col)
        poly([(x+18,y+7),(x+14,y+17),(x+23,y+17)],col)
    elif kind=='Health':
        box((x+6,y+2,x+13,y+22),col);box((x,y+8,x+20,y+15),col)
    elif kind=='Space':
        poly([(x+10,y),(x+16,y+11),(x+16,y+20),(x+4,y+20),(x+4,y+11)],col)
        ellipse((x+7,y+9,x+13,y+15),WHITE)
    elif kind=='Disaster':
        poly([(x+9,y),(x+21,y+22),(x-3,y+22)],ORANGE)
        text(x+6,y+6,'!',11,WHITE,True)
    elif kind=='Migration':
        ellipse((x+6,y,x+14,y+8),col);line((x+10,y+8,x+10,y+18),col,3)
        line((x+10,y+17,x+3,y+24),col,2);line((x+10,y+17,x+18,y+24),col,2)
    else:
        ellipse((x,y+1,x+20,y+21),None,col,2)
        line((x+10,y+2,x+10,y+21),col)
        line((x,y+11,x+20,y+11),col)

text(20,390,'12 MORE STORIES THAT SHAPE THE DAY',11,INK,True)
for j,row in enumerate(STORIES[3:15]):
    idx,headline,summary,region,field,lat,lon=row
    x=20+(j%4)*250;y=410+(j//4)*79
    if j%4:line((x-7,y-3,x-7,y+72),LINE)
    if j>=4:line((x,y-2,x+236,y-2),LINE)
    text(x,y,j+4,12,ORANGE,True)
    icon(field,x+2,y+24,TEAL)
    paragraph(x+30,y,headline,206,14,16,True,maxlines=2)
    paragraph(x+30,y+34,summary,205,10,12,maxlines=3)
    fit(x,y+65,f'{short_region[region]} / {field} · {status(idx)}',237,9.1,8.7,TEAL,True)

text(20,652,'35 QUICK BRIEFS / NEW REPORTING, ANALYSIS & FEATURES',11,INK,True)
text(730,653,'C = CONFIRMED    R = REPORTED',9,TEAL,True)
for j,row in enumerate(STORIES[15:]):
    idx,headline,summary,region,field,lat,lon=row
    column=j//18; k=j%18;x=20+column*500;y=674+k*11.9
    text(x,y,f'{j+16:02}',9.6,ORANGE,True)
    text(x+21,y,short_region[region],9.6,TEAL,True)
    fit(x+43,y,headline,392,10.6,9.2,INK,False)
    fit(x+440,y,status(idx),47,8.4,7.7,TEAL,True)

# Recognisable original continent polygons; pins refer to stories 1–15.
text(20,894,'WHERE IT HAPPENED / PINS 1–15',10,INK,True)
def project(lat,lon):return (28+(lon+180)*.78,915+(80-lat)*.45)
continents=[
 [(-168,70),(-130,72),(-114,58),(-95,50),(-81,25),(-99,16),(-115,30),(-130,49),(-154,57)],
 [(-80,12),(-51,6),(-35,-8),(-48,-28),(-68,-55),(-76,-32)],
 [(-52,60),(-40,79),(-20,82),(-23,65)],
 [(-17,35),(9,38),(33,29),(51,11),(39,-15),(21,-35),(11,-23),(-3,4),(-15,12)],
 [(-11,36),(-6,57),(26,71),(54,64),(94,77),(150,62),(179,65),(157,47),(136,34),(123,17),(105,5),(95,18),(77,7),(61,24),(43,14),(32,35),(15,45)],
 [(113,-11),(137,-12),(154,-27),(144,-39),(119,-33)],
 [(47,-14),(51,-17),(49,-25),(45,-25)],
 [(165,-35),(177,-40),(173,-47),(167,-44)],
]
for c in continents:poly([project(lat,lon) for lon,lat in c],'#AAC5BA')
# Offset crowded labels with fine leaders; geographic dots remain true to location.
offsets={1:(21,-7),2:(-3,5),3:(-7,-3),4:(-20,-18),5:(7,-19),6:(29,8),7:(-15,-14),8:(19,8),9:(-12,8),10:(-7,6),11:(4,-20),12:(-13,-17),13:(4,0),14:(-34,-8),15:(-35,8)}
for j,row in enumerate(STORIES[:15]):
    lat,lon=row[-2:];px,py=project(lat,lon);dx,dy=offsets[j+1];lx,ly=px+dx,py+dy
    ellipse((px-1.3,py-1.3,px+1.3,py+1.3),ORANGE)
    line((px,py,lx,ly),ORANGE,.6)
    ellipse((lx-5,ly-5,lx+5,ly+5),NAVY)
    text(lx-(3 if j<9 else 4.5),ly-4.7,j+1,6.8,WHITE,True)
places=['Kuwait','Kenya','G.-Bissau','Brussels','Ukraine','Jazan','US court','Solomons','Cairo','Mexico','Argentina','Canada','CIA report','UK flu','UK remarks']
for j,name in enumerate(places):
    x=327+(j//5)*89;y=915+(j%5)*13
    fit(x,y,f'{j+1} {name}',86,8.2,7.8,INK)

box((608,891,1004,984),'#E8E3D7')
text(619,897,'DATE CHECK — LEFT OUT AS OLDER NEWS',10,ORANGE,True)
for j,(idx,label) in enumerate(EXCLUDED):
    t=dt(RECORDS[str(idx)]['first_published'])
    stamp=t.strftime('%d Nov %H:%M')
    fit(619,914+j*12.5,f'{label} · {stamp} UTC',373,9,8.3,INK)

box((0,990,1024,1024),NAVY)
text(20,994,'Sources: BBC · Al Jazeera (AJ) · USGS; CIA brief attributes a New York Times investigation.',10,WHITE)
footer=f'Reported 27 Nov 2026 · Window: 26 Nov 10:00–27 Nov {cutoff.strftime("%H:%M:%S")} UTC · Early edition, not the full day'
fit(20,1009,footer,985,10,9,WHITE)

im=im.resize((1024,1024),Image.Resampling.LANCZOS)
im=im.quantize(colors=128,method=Image.Quantize.MEDIANCUT)
im.save(ROOT/'entry.png',optimize=True)
assert (ROOT/'entry.png').stat().st_size<=1024*1024
manifest=[]
for n,row in enumerate(STORIES,1):
    idx,headline,summary,region,field,lat,lon=row
    manifest.append(dict(number=n,headline=headline,summary=summary,region=region,field=field,status='CONFIRMED' if idx in confirmed else 'REPORTED',sources=confirmed.get(idx,RECORDS[str(idx)]['source']),feed_timestamp=RECORDS[str(idx)]['timestamp'],first_published=RECORDS[str(idx)]['first_published'],earliest_verified_report=RECHECK['selected'][str(idx)]['earliest_verified_report'],url=RECORDS[str(idx)]['url']))
(ROOT/'stories.json').write_text(json.dumps(dict(cutoff_utc=P['cutoff_utc'],window_start_utc=P['window_start_utc'],story_count=len(STORIES),region_count=regions,field_count=fields,stories=manifest),indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(bytes=(ROOT/'entry.png').stat().st_size,dimensions=list(im.size),stories=len(STORIES),regions=regions,fields=fields,cutoff=P['cutoff_utc'])))
