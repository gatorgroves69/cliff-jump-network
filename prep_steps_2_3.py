import csv, json, statistics as st
from collections import Counter
D='data/'
d=list(csv.DictReader(open(D+'model_table.csv')))
TEST={'Tennessee','Oregon','New York','Utah'}
VAL={'South Carolina','New Hampshire','Washington','Texas','Michigan'}
WT=['lake_pond','river_stream','reservoir','quarry_pit','ocean_estuary','other','unknown']
RT=['metamorphic','sandstone','granite_and_other_intrusive','limestone_and_dolomite','shale_and_mudstone','basalt_and_other_volcanic','unconsolidated_sediment','other','unknown']
NUM=['shore_drop_m','ruggedness_1km','tree_cover_pct']
for r in d:
    r['split']='test' if r['state'] in TEST else 'validation' if r['state'] in VAL else 'train'
    r['water_type']=r['water_type'] or 'unknown'; r['rock_type']=r['rock_type'] or 'unknown'
    assert r['water_type'] in WT and r['rock_type'] in RT
tr=[r for r in d if r['split']=='train']
sc={c:{'mean':st.mean(float(r[c]) for r in tr),'sd':st.pstdev(float(r[c]) for r in tr)} for c in NUM}
cols=['id','label','state','split','shore_drop_z','shore_drop_known','ruggedness_z','tree_cover_z','public_land']+['water_'+w for w in WT]+['rock_'+x for x in RT]
out=[]
for r in d:
    o={'id':r['id'],'label':r['label'],'state':r['state'],'split':r['split'],'shore_drop_known':r['shore_drop_known'],'public_land':r['public_land']}
    for c,n in zip(NUM,['shore_drop_z','ruggedness_z','tree_cover_z']): o[n]=round((float(r[c])-sc[c]['mean'])/sc[c]['sd'],4)
    for w in WT: o['water_'+w]=int(r['water_type']==w)
    for x in RT: o['rock_'+x]=int(r['rock_type']==x)
    out.append(o)
with open(D+'model_ready.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(out)
json.dump({'computed_from':'training rows only','test_states':sorted(TEST),'validation_states':sorted(VAL),'scaling':sc},open(D+'scaling.json','w'),indent=1)
print(len(cols)-4,'inputs'); print(Counter((r['split'],r['label']) for r in d)); print(json.dumps(sc,indent=1))
for s in ['train','validation','test']:
    for n in ['shore_drop_z','ruggedness_z','tree_cover_z']:
        v=[o[n] for o in out if o['split']==s]; print(s,n,'mean %.2f sd %.2f min %.2f max %.2f'%(st.mean(v),st.pstdev(v),min(v),max(v)))
# stats for write-up
for l in '10':
    rows=[r for r in d if r['label']==l]; n=len(rows)
    print(l,'water',{w:round(100*sum(r['water_type']==w for r in rows)/n,1) for w in WT})
    print(l,'rock',{x:round(100*sum(r['rock_type']==x for r in rows)/n,1) for x in RT})
    print(l,'public %.1f known %.1f'%(100*sum(r['public_land']=='1' for r in rows)/n,100*sum(r['shore_drop_known']=='1' for r in rows)/n))
    print(l,'rug med %.1f tree med %.1f'%(st.median(float(r['ruggedness_1km']) for r in rows),st.median(float(r['tree_cover_pct']) for r in rows)))
