import json, math
for lab in ['xbot','vrm','monster']:
    d=json.load(open(f'out2_{lab}.json')); L=d['legLen']
    for cn,c in d['clips'].items():
        row=[lab,cn,f"legLen {L:.3f}"]
        for m in ['base','raa']:
            feet=c[m]['feet']; mx=0; tot=0
            for si,s in enumerate(['left','right']):
                for seg in c['contacts'][s]:
                    st=0
                    for f in range(seg['start']+1, min(seg['end'],c['N']-2)+1):
                        a=feet[f-1][si]; b=feet[f][si]; st+=math.hypot(b[0]-a[0],b[2]-a[2])
                    mx=max(mx,st); tot+=st
            row.append(f"{m}: maxStance {mx*100:.1f}cm ({mx/L*100:.0f}% leg) belowFloor {c[m]['meshBelowFloorRel']*L*100:.1f}cm")
        print(' | '.join(row), c['diag'])
