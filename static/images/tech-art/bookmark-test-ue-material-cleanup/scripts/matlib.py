"""Offline T3D parser, metrics and PIL drawing. Plain Python + PIL."""
import re, collections, sys, json
ROOTS='BaseColor Metallic Specular Roughness Anisotropy EmissiveColor Opacity OpacityMask Normal Tangent WorldPositionOffset SubsurfaceColor ClearCoat ClearCoatRoughness AmbientOcclusion Refraction PixelDepthOffset ShadingModelFromMaterialExpression FrontMaterial Displacement'.split()
XR=re.compile(r"(\w+(?:\(\d+\))?)=\(Expression=\"?[^'\"]*'\"?[^:'\"]*:([\w]+)\"?'\"?([^)]*)\)")
def parse(path):
    raw=open(path,'rb').read(); txt=raw.decode('utf-16') if raw[:2] in (b'\xff\xfe',b'\xfe\xff') else raw.decode('utf-8','replace')
    N={}; roots={}; cls={}; cur=None; seen=0; props=collections.defaultdict(dict)
    for line in txt.splitlines():
        s=line.strip()
        k=re.match(r'Begin Object (?:Class=(\S+) )?Name="([^"]+)"',s)
        if k:
            if k[1]: cls[k[2]]=k[1].split('.')[-1]
            cur=k[2]; continue
        if s=='End Object': cur=None; continue
        if not cur: continue
        if s.startswith('ExpressionCollection'): continue
        seen+=len(re.findall(r'\(Expression=',s))
        for a in XR.finditer(s):
            ex=dict(re.findall(r'(\w+)=(-?\w+)',a[3])); t=(a[2],int(ex.get('OutputIndex',0)),tuple(ex.get(q,'0') for q in ('Mask','MaskR','MaskG','MaskB','MaskA')))
            if cur.endswith('EditorOnlyData'): roots[a[1]]=t
            else: N.setdefault(cur,{}).setdefault('ins',{})[a[1]]=t
        if '=' in s and '(Expression=' not in s: p,v=s.split('=',1); props[cur][p]=v
    out={}
    for n,c in cls.items():
        if not c.startswith('MaterialExpression') : continue
        p=props[n]; out[n]=dict(cls=c[18:],ins=N.get(n,{}).get('ins',{}),x=int(p.get('MaterialExpressionEditorX',0)),y=int(p.get('MaterialExpressionEditorY',0)),param=p.get('ParameterName','').strip('"'),props=p)
    got=sum(len(v['ins']) for v in out.values())+len(roots)
    assert got==seen,('parser missed inputs',got,seen)
    top=props.get(next(iter(cls)),{}); return dict(nodes=out,roots=roots,rootpos=(int(top.get('EditorX',0)),int(top.get('EditorY',0))))
def comments(g): return {n:v for n,v in g['nodes'].items() if v['cls']=='Comment'}
def live(g):
    st=[t[0] for t in g['roots'].values()]; s=set()
    while st:
        n=st.pop()
        if n in s: continue
        s.add(n); st+=[t[0] for t in g['nodes'][n]['ins'].values()]
    return s
def edges(g): return [(t[0],n,p,t) for n,v in g['nodes'].items() for p,t in v['ins'].items()]
# estimated node sizes in graph units, calibrated against the 5.2 editor capture (see memo)
ROWS={'LinearInterpolate':3,'SmoothStep':3,'Clamp':3,'Fresnel':3,'TextureSample':6,'VectorParameter':5,'Constant3Vector':4}
def size(v):
    c=v['cls']  # width/height read off the 1:1 and -5/-6 zoom captures (1 unit = 1 px at 1:1), rounded up
    if c=='TextureSample': return (145,230)
    if c=='VectorParameter': return (215,195)
    if c=='Constant3Vector': return (135,165)
    if c=='ScalarParameter': return (165,80)
    if c=='Constant': return (120,66)
    r=ROWS.get(c,2 if len(v['ins'])>1 else 1); return (115 if c in('ComponentMask','AppendVector','LinearInterpolate','SmoothStep','TextureCoordinate','VertexNormalWS','PixelNormalWS') else 100,40+29*r)
def dist(a,b): return ((a['x']-b['x'])**2+(a['y']-b['y'])**2)**.5
def metrics(g):
    N={n:v for n,v in g['nodes'].items() if v['cls']!='Comment'}; lv=live(g); E=edges(g); rx,ry=g['rootpos']; R=dict(x=rx,y=ry)
    d=[dist(N[a],N[b]) for a,b,_,_ in E]; dr=[dist(N[t[0]],R) for t in g['roots'].values()]
    ov=set(); L=list(N.items()); pairs=0
    for i,(a,va) in enumerate(L):
        wa,ha=size(va)
        for b,vb in L[i+1:]:
            wb,hb=size(vb)
            if va['x']<vb['x']+wb and vb['x']<va['x']+wa and va['y']<vb['y']+hb and vb['y']<va['y']+ha: pairs+=1; ov|={a,b}
    xs=[v['x'] for v in N.values()]; ys=[v['y'] for v in N.values()]
    return dict(nodes=len(N),orphans=len(set(N)-lv),distinct_positions=len({(v['x'],v['y']) for v in N.values()}),expression_wires=len(E),root_wires=len(dr),wires_over_1200=sum(x>1200 for x in d+dr),of_which_root=sum(x>1200 for x in dr),longest=round(max(d+dr)),mean_wire=round(sum(d+dr)/len(d+dr)),backward=sum(N[a]['x']>=N[b]['x'] for a,b,_,_ in E),overlap_nodes=len(ov),overlap_pairs=pairs,comments=len(comments(g)),extent=[max(xs)-min(xs),max(ys)-min(ys)])
COL={'TextureSample':(70,120,180),'ScalarParameter':(90,150,80),'VectorParameter':(170,140,60),'Constant':(110,130,90),'Constant3Vector':(150,130,80),'TextureCoordinate':(160,60,60)}
def draw(g,out,W=2400,bands=None,box=None):
    from PIL import Image,ImageDraw,ImageFont
    N={n:v for n,v in g['nodes'].items() if v['cls']!='Comment'}; lv=live(g); rx,ry=g['rootpos']
    x0,y0,x1,y1=box or (min([v['x'] for v in N.values()]+[rx])-200,min([v['y'] for v in N.values()]+[ry])-250,max([v['x'] for v in N.values()]+[rx])+450,max([v['y'] for v in N.values()]+[ry])+400)
    s=2*W/(x1-x0); H=int((y1-y0)*s); im=Image.new('RGB',(2*W,H),(30,30,32)); d=ImageDraw.Draw(im); P=lambda x,y:((x-x0)*s,(y-y0)*s)
    F=lambda z:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',max(8,int(z)))
    for i,b in enumerate(bands or []):
        c=[(60,90,130),(120,80,50),(70,110,70),(110,70,110),(120,110,50),(50,110,110),(120,60,70),(80,80,120)][i%8]
        d.rectangle([P(b['x'],b['y']),P(b['x']+b['w'],b['y']+b['h'])],fill=tuple(q//3+12 for q in c),outline=c,width=3); d.text(P(b['x']+30,b['y']+20),b['title'],fill=(235,235,235),font=F(75*s))
    def wire(a,b,k,L):
        p0=P(*a); p3=P(*b); t=max(60*s,abs(p3[0]-p0[0])*.5); q=[]
        for i in range(25):
            u=i/24; q.append(tuple((1-u)**3*p0[j]+3*(1-u)**2*u*(p0[j]+(t if j==0 else 0))+3*(1-u)*u*u*(p3[j]-(t if j==0 else 0))+u**3*p3[j] for j in (0,1)))
        d.line(q,fill=k,width=3 if L else 2)
    for a,b,p,_ in edges(g):
        va,vb=N[a],N[b]; long=dist(va,vb)>1200; i=list(vb['ins']).index(p); wire((va['x']+size(va)[0],va['y']+40),(vb['x'],vb['y']+40+28*i),(225,70,60) if long else (150,150,155) if b in lv else (85,85,85),long)
    for i,(p,t) in enumerate(g['roots'].items()):
        va=N[t[0]]; wire((va['x']+size(va)[0],va['y']+40),(rx,ry+40+30*i),(225,70,60) if dist(va,dict(x=rx,y=ry))>1200 else (230,200,90),True)
    for n,v in N.items():
        w,h=size(v); c=COL.get(v['cls'],(95,100,105)); 
        if n not in lv: c=(150,40,150)
        d.rectangle([P(v['x'],v['y']),P(v['x']+w,v['y']+h)],fill=c,outline=(15,15,15)); d.text(P(v['x']+6,v['y']+3),(v['param'] or v['cls'])[:18],fill=(255,255,255),font=F(17*s))
    d.rectangle([P(rx,ry),P(rx+250,ry+400)],fill=(190,150,90),outline=(255,230,160),width=3); d.text(P(rx+10,ry+10),'OUTPUT',fill=(0,0,0),font=F(45*s))
    im.resize((W,H//2),Image.LANCZOS).save(out)
if __name__=='__main__':
    for f in sys.argv[1:]: print(f,json.dumps(metrics(parse(f))))
