import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
W,H=1242,2208;S=2
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def cv(c):
    im=Image.new("RGB",(W*S,H*S),c);return im,ImageDraw.Draw(im)
def P(d,pts,c): d.polygon([(x*S,y*S) for x,y in pts],fill=c)
def R(d,a,b,c,e,col,r=0): d.rounded_rectangle([a*S,b*S,c*S,e*S],r*S,fill=col)
def El(d,a,b,c,e,col): d.ellipse([a*S,b*S,c*S,e*S],fill=col)
def Ln(d,pts,col,w): d.line([(x*S,y*S) for x,y in pts],fill=col,width=int(w*S),joint="curve")
def done(im,blur=0):
    im=im.resize((W,H),Image.LANCZOS)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im).astype(np.float32)/255
def glow(cx,cy,r,p=2,sx=1,sy=1): return np.exp(-((((xx-cx)/sx)**2+((yy-cy)/sy)**2)/r**2)**(p/2))[...,None]
def col(*c): return np.array(c,np.float32)/255
def mask(f,blur):
    im=Image.new("L",(W*S,H*S),0);f(ImageDraw.Draw(im));im=im.resize((W,H),Image.LANCZOS)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    return (np.asarray(im).astype(np.float32)/255)[...,None]
rng=np.random.default_rng(1)
def fog(s,seed):
    r=np.random.default_rng(seed);o=0
    for k in(4,8,16,32): o=o+cv2.resize(r.random((k*2,k)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)/k*4
    o=(o-o.min())/(o.max()-o.min());return o[...,None]**s
MOON=col(120,150,190);WARM=col(255,190,110)
def figure(d,cx,top,bot,c=255):
    h=bot-top;w=h*.105
    El(d,cx-w*.42,top,cx+w*.42,top+h*.135,c)
    P(d,[(cx-w*.16,top+h*.11),(cx+w*.16,top+h*.11),(cx+w*.2,top+h*.18),(cx+w*.95,top+h*.215),(cx+w*1.0,top+h*.3),(cx+w*.62,top+h*.62),(cx+w*.55,bot),(cx-w*.55,bot),(cx-w*.62,top+h*.62),(cx-w*1.0,top+h*.3),(cx-w*.95,top+h*.215),(cx-w*.2,top+h*.18)],c)
    for s in(-1,1):
        Ln(d,[(cx+s*w*.88,top+h*.24),(cx+s*w*1.12,top+h*.46),(cx+s*w*1.02,top+h*.7)],c,w*.24)
        for k in range(4): Ln(d,[(cx+s*w*(.92+.07*k),top+h*.69),(cx+s*w*(.86+.11*k),top+h*.78)],c,w*.055)
def ext(two):
    g=(yy/H)[...,None];im=col(10,16,32)*(1-g)+col(44,62,88)*g
    im=im+fog(2,5)*col(50,65,90)*.55
    im=im+glow(900,430,95,8)*col(215,220,210)*.85+glow(900,430,330)*col(90,110,140)*.5
    def hill(d): P(d,[(0,1240),(300,1160),(700,1130),(1242,1200),(1242,2208),(0,2208)],255)
    m=mask(hill,2);im=im*(1-m)+col(9,13,20)*m
    def tree(d):
        r=np.random.default_rng(8)
        def br(x,y,a,l,w):
            if w<1.2: return
            x2,y2=x+np.cos(a)*l,y+np.sin(a)*l;Ln(d,[(x,y),(x2,y2)],255,w)
            for _ in range(3): br(x2,y2,a+r.uniform(-.65,.65),l*r.uniform(.6,.85),w*.62)
        br(130,1250,-1.5,230,34);br(1165,1240,-1.65,170,24)
    def house(d):
        R(d,330,790,900,1190,255);P(d,[(280,800),(470,520),(760,520),(950,800)],255);R(d,700,470,765,640,255)
        P(d,[(520,800),(615,610),(710,800)],255);R(d,300,1170,930,1200,255)
    m=mask(house,0);im=im*(1-m)+(col(13,17,26)+col(8,10,16)*(np.sin(yy/7)[...,None]>.6))*m
    def win(d,l):
        for a,b in l: R(d,a,b,a+84,b+120,255)
    m=mask(lambda d:win(d,[(395,860),(750,860),(395,1030),(750,1030)]),0);im=im*(1-m)+col(24,34,50)*m
    m=mask(lambda d:R(d,565,1010,665,1180,255),0);im=im*(1-m)+col(20,16,18)*m
    m=mask(lambda d:win(d,[(573,690)]),0);im=im*(1-m)+col(255,196,110)*m;im=im+glow(615,750,150)*WARM*.32
    if two:
        m=mask(lambda d:win(d,[(750,860)]),0);im=im*(1-m)+col(120,140,150)*m
        f=mask(lambda d:figure(d,792,872,1160),1.2)*m;im=im*(1-f)+col(4,5,8)*f
    def bars(d):
        for a,b in[(395,860),(750,860),(395,1030),(750,1030),(573,690)]:
            R(d,a+40,b,a+45,b+120,255);R(d,a,b+56,a+84,b+61,255)
    m=mask(bars,0);im=im*(1-m)+col(12,15,22)*m
    m=mask(tree,.6);im=im*(1-m)+col(5,7,12)*m
    return im+fog(2,9)*glow(620,1230,420,2,2,.35)*col(80,100,125)*.5
def door():
    im,d=cv((104,100,96))
    for k in range(0,W,92): R(d,k,0,k+3,H,(88,84,82))
    R(d,250,250,990,1780,(150,140,128));R(d,290,290,950,1780,(84,56,46))
    for a,b,c,e in[(345,760,600,1130),(640,760,895,1130),(345,1190,600,1640),(640,1190,895,1640)]:
        R(d,a,b,c,e,(58,38,32));R(d,a+14,b+14,c-14,e-14,(94,64,52));R(d,a+34,b+34,c-34,e-34,(80,53,44))
    for k in range(3): R(d,345+190*k,350,515+190*k,680,(140,170,200))
    R(d,840,1010,925,1190,(150,130,90),14);El(d,846,1105,919,1178,(205,180,120));El(d,850,900,922,972,(190,165,110));R(d,878,912,894,960,(70,55,40),4)
    R(d,0,1780,W,H,(60,46,38))
    for k in range(12): Ln(d,[(k*110,1780),(k*160-300,H)],(44,33,28),3)
    b=done(im)
    li=.10+glow(610,520,520)*.75+glow(880,1010,210)*.75
    o=b*li*col(170,195,235)*1.25+glow(610,510,330,2,1.1,.6)*MOON*.28
    return o
def hall(lit,fig=0):
    im,d=cv((0,0,0));a,b,c,e=470,650,772,1120
    P(d,[(0,0),(W,0),(c,b),(a,b)],(120,116,110));P(d,[(0,H),(W,H),(c,e),(a,e)],(110,78,58))
    P(d,[(0,0),(a,b),(a,e),(0,H)],(142,128,112));P(d,[(W,0),(c,b),(c,e),(W,H)],(132,118,104));R(d,a,b,c,e,(150,136,120))
    for k in range(-7,8): Ln(d,[(621+k*21,e),(621+k*150,H)],(78,54,40),2.5)
    P(d,[(560,e),(682,e),(900,H),(342,H)],(92,38,40));P(d,[(572,e),(670,e),(850,H),(392,H)],(118,52,50))
    def wall(x,s): # y extents of a side wall at x
        q=x/a if s<0 else (W-x)/(W-c);return b*q,H-(H-e)*q
    for s,xs in((-1,[(110,240),(330,400)]),(1,[(1132,1002),(912,842)])):
        for x1,x2 in xs:
            f=lambda x,p:wall(x,s)[0]+(wall(x,s)[1]-wall(x,s)[0])*p
            P(d,[(x1,f(x1,.2)),(x2,f(x2,.2)),(x2,f(x2,1)),(x1,f(x1,1))],(170,158,140))
            g=(x2-x1)*.1;P(d,[(x1+g,f(x1+g,.225)),(x2-g,f(x2-g,.225)),(x2-g,f(x2-g,1)),(x1+g,f(x1+g,1))],(86,62,50))
            k=x2-(x2-x1)*.22;yk=f(k,.62);El(d,k-7,yk-7,k+7,yk+7,(210,180,110))
    for s in(-1,1):
        X=[0,a] if s<0 else [W,c]
        Ln(d,[(X[0],wall(X[0],s)[1]),(X[1],wall(X[1],s)[1])],(190,176,158),7)
    R(d,556,760,686,e,(170,158,140));R(d,566,772,676,e,(20,16,18))
    El(d,585,560,657,592,(250,235,200));Ln(d,[(621,470),(621,565)],(60,50,45),4)
    o=done(im)
    if lit:
        l=.16+glow(621,700,560,2,1,1.25)*1.0;o=o*l*col(255,205,140)*1.15+glow(621,578,120)*WARM*.75+glow(621,600,300)*WARM*.22
    else:
        l=.05+glow(621,900,330)*.42+glow(240,1500,420)*.20;o=o*l*col(130,160,215)*1.15
        if fig:
            m=mask(lambda d:figure(d,621,762,1135),1.5);o=o+glow(621,900,170)*MOON*.5;o=o*(1-m)+col(2,3,5)*m
    return o
def spk():
    im,d=cv((70,64,64))
    for k in range(0,W,138): R(d,k,0,k+66,1230,(77,70,70))
    R(d,0,1230,W,1300,(120,84,60));R(d,0,1300,W,H,(52,38,32))
    R(d,120,960,235,1230,(120,50,46),4);R(d,238,1000,310,1230,(60,82,84),4);R(d,313,940,372,1230,(140,120,80),4)
    R(d,960,1080,1110,1230,(120,100,86),18);
    for k in range(7): Ln(d,[(1035,1090),(975+k*22,930-abs(3-k)*-14)],(52,84,60),9)
    R(d,450,640,792,1235,(48,50,56),70)
    for y in range(740,1200,15):
        for x in range(474,772,15): El(d,x,y,x+6,y+6,(26,27,31))
    El(d,452,630,790,740,(62,65,72));El(d,480,642,762,728,(30,31,36))
    o=done(im);l=.09+glow(621,820,430)*.32;return o*l*col(150,175,220)*1.3
def ring():
    m=mask(lambda d:d.ellipse([462*S,634*S,780*S,736*S],outline=255,width=9*S),1)
    return m*col(120,230,255)+glow(621,690,300,2,1.1,.8)*col(40,130,170)*.55+glow(621,1250,360,2,1.4,.25)*col(40,130,170)*.4
def bed(fig):
    im,d=cv((86,88,100))
    R(d,120,330,520,960,(150,146,140));R(d,145,355,495,935,(120,150,190));R(d,314,355,326,935,(150,146,140));R(d,145,640,495,652,(150,146,140))
    P(d,[(60,290),(190,290),(150,700),(170,1010),(50,1010)],(70,60,78));P(d,[(580,290),(450,290),(490,700),(470,1010),(590,1010)],(70,60,78))
    R(d,0,1420,W,H,(58,44,40))
    R(d,960,1130,1200,1480,(96,66,50),6);R(d,980,1190,1180,1290,(80,54,42));El(d,1068,1228,1092,1252,(190,160,100))
    R(d,1068,1000,1092,1130,(150,120,80));El(d,1030,1110,1130,1142,(150,120,80));P(d,[(1020,860),(1140,860),(1180,1010),(980,1010)],(200,186,160))
    R(d,40,1000,110,1560,(92,62,48),10);R(d,90,1290,930,1500,(160,164,176),30);R(d,100,1190,330,1310,(205,208,216),44)
    El(d,215,1150,335,1262,(64,44,40));El(d,262,1168,340,1256,(196,160,140))
    P(d,[(300,1310),(330,1225),(420,1180),(560,1215),(700,1200),(800,1240),(930,1290),(935,1540),(280,1540)],(112,120,150))
    for a in(400,540,690,820): Ln(d,[(a,1215),(a+30,1350),(a+10,1530)],(92,98,126),7)
    o=done(im,.4);l=.07+glow(320,640,430)*.8+glow(480,1230,420,2,1.3,.6)*.55
    o=o*l*col(150,180,235)*1.25+glow(320,640,330)*MOON*.22
    if fig:
        m=mask(lambda d:figure(d,800,500,1700),3)*mask(lambda d:R(d,0,0,W,1225,255),10)
        o=o+glow(800,850,330)*MOON*.13;o=o*(1-m)+col(3,4,7)*m
    return o
def lamp(hand,on=0):
    im,d=cv((84,84,96))
    R(d,0,1230,W,H,(96,66,50));R(d,0,1230,W,1250,(130,92,70))
    if on:
        figure(d,960,60,2500,(5,4,6))
    R(d,452,820,488,1190,(160,128,84));El(d,350,1165,590,1250,(170,136,90));P(d,[(330,430),(610,430),(720,830),(220,830)],(205,190,160))
    c=[(560,1215),(700,1250),(820,1225),(880,1130),(905,1010),(930,880)]
    q=np.array(c,float);T=np.linspace(0,5,80);pts=[(np.interp(t,range(6),cv2.GaussianBlur(q[:,0:1],(1,3),0)[:,0]),np.interp(t,range(6),q[:,1])) for t in T]
    if on: Ln(d,[(560,1215),(640,1330),(690,1500),(700,1700)],(20,16,18),11)
    elif hand: Ln(d,pts,(34,30,32),11)
    else: Ln(d,[(560,1215),(760,1262),(980,1240),(1242,1255)],(34,30,32),11)
    if hand:
        k=(116,118,124);z=(70,72,80)
        P(d,[(1242,690),(1040,800),(985,860),(1000,990),(1070,1010),(1242,900)],k)
        for i,(y,l) in enumerate([(850,150),(900,175),(950,165),(998,130)]):
            Ln(d,[(1040,y-8),(1040-l*.62,y-30),(1040-l,y+22)],z,40);Ln(d,[(1040,y-10),(1040-l*.62,y-32),(1040-l,y+18)],k,33)
            El(d,1040-l-17,y+2,1040-l+17,y+40,k);P(d,[(1040-l-14,y+20),(1040-l+12,y+20),(1040-l-4,y+72)],(44,42,46))
        Ln(d,[(1010,850),(940,800),(880,835)],k,34)
    o=done(im)
    if on: return np.clip(o*(.25+glow(470,650,620)*1.2)*col(255,205,140)*1.3+mask(lambda d:P(d,[(330,430),(610,430),(720,830),(220,830)],255),2)*WARM*.8+glow(470,640,420)*WARM*.45,0,1)
    l=.05+glow(520,800,520)*.36
    if hand: l=l+glow(960,900,230)*.5
    return o*l*col(145,175,230)*1.35
def build():
    A=dict(ext=ext(0),ext2=ext(1),door=door(),hall=hall(0),halllit=hall(1),hallfig=hall(0,1),spk=spk(),ring=ring(),bed=bed(0),bed2=bed(1),lamp=lamp(0),lamp2=lamp(1),flash=lamp(0,1))
    G=dict(hall=.62,hallfig=.62,spk=.66,lamp=.72,lamp2=.72,flash=1,halllit=.95)
    return {k:(np.clip(v,0,1.3)**G.get(k,.85)).astype(np.float32) for k,v in A.items()}
