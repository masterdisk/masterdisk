"""Draws a year of commits that rebuilds itself into a name. Reads days.json, writes history-*.svg."""
import json,random,datetime,sys,os
here=os.path.dirname(os.path.abspath(__file__));out=sys.argv[1] if len(sys.argv)>1 else here
G=json.load(open(f'{here}/glyphs.json'));D=json.load(open(f'{here}/days.json'));days=D['days']
W,H,T,LEAD=1200,560,15,.0
FONT={'E':'11111 10000 10000 11110 10000 10000 11111','D':'11110 10001 10001 10001 10001 10001 11110','U':'10001 10001 10001 10001 10001 10001 01110','A':'01110 10001 10001 11111 10001 10001 10001','R':'11110 10001 10001 11110 10100 10010 10001','C':'01110 10001 10000 10000 10000 10001 01110','O':'01110 10001 10001 10001 10001 10001 01110','S':'01111 10000 10000 01110 00001 00001 11110','T':'11111 00100 00100 00100 00100 00100 00100'}
NAME=('EDUARD','COSTEA')
def n(v):return ('%.1f'%v).rstrip('0').rstrip('.')
def mix(a,b,u):
    f=lambda c:[int(c[i:i+2],16) for i in(1,3,5)]
    return '#%02x%02x%02x'%tuple(round(p+(q-p)*u) for p,q in zip(f(a),f(b)))
THEME={'dark':dict(ramp=['#21262d','#6b2414','#b83a1b','#f0701f','#ffc53d'],grad=['#ffdf6b','#ff8a24','#e5341f'],hot='#fff6d6',fg='#f5efe0',mut='#9198a1'),
'light':dict(ramp=['#e6e9ed','#ffd494','#ff9f45','#ec5a1c','#a82410'],grad=['#f7a012','#ea541a','#a51b12'],hot='#5a0d08',fg='#1f2328',mut='#59636e')}
start=datetime.date.fromisoformat(days[0][0]);lead0=(start.weekday()+1)%7
cells=[((i+lead0)//7,(i+lead0)%7,c) for i,(_,c) in enumerate(days)]
cols=cells[-1][0]+1;CP=1160/cols;CS=CP*.8;CX=20+CP/2;CY=304+CP/2
act=sorted(c for *_,c in cells if c);q=[act[int(len(act)*f)] for f in(.25,.5,.75)] if act else [1,2,3]
level=lambda c:0 if not c else 1+sum(c>=x for x in q)
P=33.0;S=29.0;ox=(W-(6*6-1)*P)/2+P/2;oy=(H-15.6*P)/2+P/2
pix=[(ox+(li*6+c)*P,oy+(ln*8.6+r)*P,ln*8.6+r) for ln,w in enumerate(NAME) for li,ch in enumerate(w) for r,bits in enumerate(FONT[ch].split()) for c,b in enumerate(bits) if b=='1']
def plan():
    rnd=random.Random(4);order=sorted(range(len(cells)),key=lambda i:(cells[i][2]>0,cells[i][2]),reverse=True)[:len(pix)]
    order.sort(key=lambda i:(cells[i][0],cells[i][1]));tgt=sorted(pix,key=lambda p:(p[0]+rnd.uniform(-60,60)))
    return dict(zip(order,tgt))
def anim(attr,keys,spl=True,discrete=False):
    if keys[0][0]>0:keys=[(0,keys[0][1])]+keys
    if keys[-1][0]<T:keys=keys+[(T,keys[-1][1])]
    k=';'.join(('%.3f'%(t/T)).rstrip('0').rstrip('.') for t,_ in keys);v=';'.join(str(x) for _,x in keys)
    ease=' calcMode="discrete"' if discrete else ''
    return f'<animate attributeName="{attr}" dur="{T}s" repeatCount="indefinite" values="{v}" keyTimes="{k}"{ease}/>'
def draw(theme,still):
    t=THEME[theme];R=t['ramp'];pl=plan();rnd=random.Random(9);o=''
    def grad(r):
        u=r/14.6;a,b,c=t['grad'];return mix(a,b,u*2) if u<.5 else mix(b,c,u*2-1)
    for i,(cx,cy,c) in enumerate(cells):
        x,y=CX+cx*CP,CY+cy*CP;col=R[level(c)];t0=.3+3.1*cx/cols+cy*.025;g=pl.get(i)
        rect=f'<rect x="-10" y="-10" width="20" height="20" rx="4"'
        if still:
            if g:o+=f'<g transform="translate({n(g[0])} {n(g[1])})scale({S/20})">{rect} fill="{grad(g[2])}"/></g>'
            continue
        s0=CS/20
        if not g:
            f=anim('fill',[(t0,R[0]),(t0+.15,col),(12.6,col),(12.7,R[0])]) if c else ''
            e=4.3+rnd.random()*.6
            o+=f'<g transform="translate({n(x)} {n(y)})scale({s0:.3f})">{rect} fill="{R[0]}">{f}{anim("opacity",[(e,1),(e+.4,0),(13.9,0),(14.6,1)])}</rect></g>';continue
        a=4.5+1.1*(g[0]/W)+rnd.random()*.25;b=a+1.15;d=12.3+1.0*(g[0]/W)+rnd.random()*.2;e=d+1.1
        dx,dy=g[0]-x,g[1]-y;k=rnd.uniform(.25,.5)*(1 if i%2 else -1)
        q1=(max(60,min(W-60,(x+g[0])/2-dy*k)),max(-20,(y+g[1])/2+dx*k*.35-60))
        path=f'M{n(x)} {n(y)}Q{n(q1[0])} {n(q1[1])} {n(g[0])} {n(g[1])}'
        kt=lambda L:';'.join(('%.3f'%(v/T)).rstrip('0').rstrip('.') for v in L)
        mot=f'<animateMotion dur="{T}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1;0;0" keyTimes="{kt([0,a,b,d,e,T])}" calcMode="spline" keySplines="0 0 1 1;.6 0 .15 1;0 0 1 1;.6 0 .15 1;0 0 1 1"/>'
        s1=S/20;sc=f'<animateTransform attributeName="transform" type="scale" dur="{T}s" repeatCount="indefinite" values="{s0:.3f};{s0:.3f};{s1*1.25:.3f};{s1};{s1};{s0:.3f};{s0:.3f}" keyTimes="{kt([0,a,b,b+.25,d,e,T])}"/>'
        gc=grad(g[2]);w=7.7+1.5*(g[0]+g[1]*.6)/(W+H*.6);w2=w+2.3
        keys=[(0,R[0])]+([(t0,R[0]),(t0+.15,col)] if c else [])+[(a,col),((a+b)/2,t['hot']),(b+.25,gc),(w,gc),(w+.18,t['hot']),(w+.6,gc),(w2,gc),(w2+.18,t['hot']),(w2+.6,gc),(d,gc),(e,R[0])]
        o+=f'<g>{mot}<g transform="scale({s0:.3f})">{sc}{rect} fill="{R[0]}">{anim("fill",keys)}</rect></g></g>'
    if not still:
        h='';sz=.96;tot=0;frames=[];per=[0]*cols
        for cx,_,c in cells:per[cx]+=c
        for c in range(cols):
            tot+=per[c];ts=.3+3.1*c/cols
            if not frames or frames[-1][1]!=tot:frames.append((ts,tot))
        frames=[(0,0)]+[f for f in frames if f[1]]
        def num(v):
            x=20;r='';wide=max(G[c][1] for c in '0123456789')*sz
            for j,ch in enumerate(f'{v:,}'):
                gw=G[ch][1]*sz;a=gw if ch==',' or not j else wide
                r+=f'<use href="#d{"c" if ch=="," else ch}" transform="translate({n(x+(a-gw)/2)} 200)"/>';x+=a+7
            return r
        for j,(ts,v) in enumerate(frames):
            end=frames[j+1][0] if j+1<len(frames) else 14.4
            k=[(ts,'visible'),(end,'hidden')] if ts==0 else [(0,'hidden'),(ts,'visible'),(end,'hidden')]
            h+=f'<g visibility="{"visible" if j==0 else "hidden"}">{anim("visibility",k,discrete=True)}{num(v)}</g>'
        lab=G[D['unit']+' in the last year'][0]
        mon='';last=None
        for i,(d,_) in enumerate(days):
            m=d[5:7];cx=cells[i][0]
            if d[8:]=='01' and cx<cols-1:mon+=f'<path transform="translate({n(CX+cx*CP-CS/2)} 290)" d="{G[datetime.date.fromisoformat(d).strftime("%b")][0]}"/>'
        o=f'<defs>{"".join(f"""<path id="d{"c" if c=="," else c}" d="{G[c][0]}" />""" for c in "0123456789,")}</defs><g fill="{t["fg"]}">{anim("opacity",[(4.4,1),(4.9,0),(14.2,0),(14.8,1)])}{h}<g fill="{t["mut"]}"><path transform="translate(24 246)" d="{lab}"/>{mon}</g></g>'+o
    total=sum(c for _,c in days)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Eduard Costea. A year of {total:,} {D["unit"]} rearranges itself into the name.">{o}</svg>'
for th in THEME:
    open(f'{out}/history-{th}.svg','w').write(draw(th,0));open(f'{out}/history-{th}-still.svg','w').write(draw(th,1))
print(len(pix),'pixels',len(cells),'days')
