import gc,json,os,struct,urllib.request as i;B=9**9;W=int.bit_count;C=int.bit_length;A=[0,*(1<<i for i in range(36))];g='8:7825424423344534434455444476853645353545554342444454453434,/046353645755456366544554542/023454534425462454455634555463424534524454634253565544534333343345443444555444554454545445456525443714374366255445267544444554545445443443544446344344466643434444444544444444444545545454445444544454444444434444435445444443444444543544324466554444435444454445444544454554564252445544543544545644654445655555365445534553554255345343435425344533445553632566353554553454444542544435443654555445333355445455444445555444444443444444434444444444444455554444444555544444554445445454554544444444444444444444444444444444354443444444554453444444444434444444344444444434454445544544555545554544444454444554334555544444444444444444444444444444477533344453454544444444555545544544555445444544454434433444444444434544344445543454333556544445444443453344445445444444/040133564431336634314474554.00/4324535344276255345624543635755544434355533334567554315256554445444554445544454263455547365652434535636558637544334345455543455455334444445545345445433324256463677447336764962310025244644455555365245443444554119:-7611454365346434345332222335354327415732535555654354361632095447224443666374453642673455454543552553355356424644645576543354344454445444444455444445555455445444544444434534444444444544444434544444354234555554554434534444444444444444444345736637553535443154344555553854635744345444443644354435354-11233354549663565562645335415114445634553446444544735453462333356455454544544444345344443444444434544454445444545545555455545444544544443454545566344344444444455445454544544444444192241246443532745434455332136533523534333344345345443435554455701433655855477546344152623455355544353446454645644434566422445445545444445445455443443444354344444444444544455454454444444444445445455445544654444445444544544444444444444444444576543344444444444354344555545555444455445444545445344443444444444444434454444443544334554544544444443544445444544454554566544444344454444444345455445545445445445444545445344444444444444444344544444443544434454454554434544445444444444444444433455432526446336544545544333343344334444455544534555355355354535335344734443575435665424545544555445444533543455444434355633522454653353554443634634334544444444354445445435355454666634542643243556323563343575644444444436445554543444444544,.01346561224254345544572454.1/033246434334535434547443542877555444445555433433146538/8386453445554535545345356454365555NFCC113343434746322335545866YDGF585225635651555444352444245/555455545444543543445434443355554445544444443444532543652308';H=400;I={};N=[[0]*2341,[0]*2341];Y=M=G=F=X=0
def a(a):
 h=a.split();k=j=b=0
 for i,r in zip(O,h[0]):k|=(r in 'bB')<<i;j|=(r in 'wW')<<i;b|=(r in 'BW')<<i
 return k,j,b,h[1]!='b',int(h[2])
def P(e,f,b,a,q):p=e&b;h=(q>>4&f)>>4|(q>>5&f)>>5;k=(q<<4&f)<<4|(q<<5&f)<<5;return e&k|p&h if a else e&h|p&k
def Q(j,i,c,h,d,x,b,N,a,z):
 f=0
 for w in((4,5,-4,-5)if a==0 else(-4,-5,4,5))[:4 if c else 2]:
  I=i<<w if w>0 else i>>-w
  if not I&h:continue
  R=I<<w if w>0 else I>>-w;e=j+2*w
  if R&d:
   f=1;g=N+(R,)if N else None
   if not c and R&J[a]:z.append((N[0],R,x|I,g)if N else b|e<<6|(x|I)<<12)
   else:Q(e,R,c,h&~I,(d|i|I)&~R,x|I,b,g,a,z)
 if not f and x:z.append((N[0],i,x,N)if N else b|j<<6|x<<12)
def U(e,f,b,a,y=None):
 q=R&~(e|f);g=y is None
 if g:y=P(e,f,b,a,q)
 z=[]
 if y:
  while y:i=y&-y;y^=i;Q(C(i),i,i&b,f,q|i,0,C(i),(i,)if g else None,a,z)
  return z
 p=e&b;d=1-2*a
 for h,w in(e,4*d),(e,5*d),(p,-4*d),(p,-5*d):
  Y=(h<<w if w>0 else h>>-w)&q if h else 0
  while Y:s=Y&-Y;Y^=s;z.append(65*C(s)-w)
 if g:return[(A[c&63],A[c>>6],0,(A[c&63],A[c>>6]))for c in z]
 return z
O=[i for i in range(36)if i%9-4];h={1<<p:chr(97+2*(i%4)+i//4%2)+str(i//4+1)for i,p in enumerate(O)};R=66567790575;J=15<<32,15
def c():
 r=iter(g);b=[]
 for E in range(21):
  V=[0]*132
  for h in range(128):
   if 27<h<32 or 63<h<68:continue
   V[h]=(-V[h^95]if E==20 and h>=64 else V[h-4]+V[h-1]>>1)+ord(next(r))-52
  b.append(V)
 p,k=b[:20],b[20];m=[10,3,13,3,5,3,14,14,7,4,12,11,6,6,10,9,8,4,1,15];j=[192,49,22,-67,-6,13,32,-273,106,-104,19,215,-14,-115,-12,15,10,47,34,-260];a=j+[-c for c in j];e=[sum(p[E][h]<<8*E for E in range(20))for h in range(128)];d=sum(128+m[E]<<8*E for E in range(20));l=d+(d<<160)+(134219776<<320);f=[[0]*37 for u in range(4)]
 for t,i in enumerate(O):
  for D in range(4):h=D*32+t;f[D][i+1]=e[h]+(e[h^95]<<160)+(k[h]<<320)+(k[h^95]<<336)+(1<<352)
 n=[0]*128+[*range(24)]+[24]*104;o=tuple(eval('lambda t,L=L:('+'+'.join(f'L[{E}][t[{E}]]'for E in range(40))+f')//24+4*t[{40+s}]-8191',{'L':[[q*c for q in n]for c in j]})for s,j in enumerate((a,a[20:]+a[:20])));return l,f,o
f=struct.Struct('<40B2HB').unpack;K,D,L=c()
def d(k,j,b):
 a=K
 for d,X in enumerate((k&~b,k&b,j&~b,j&b)):
  c=D[d]
  while X:s=X&-X;X^=s;a+=c[C(s)]
 return a
def S(a,g,K,c,l):b=L[a](f(l.to_bytes(45,'little')));A=min(40-g,H-c);return K+(b-K)*A//20 if A<20 else b
def V(o,b,a,u):e=J[a];d=N[a];o.sort(key=lambda c:(W(c>>12)+W(c>>12&b)<<15)+((not A[c&63]&b and A[c>>6&63]&e>0)<<14)+((c==u)<<20)+(d[c]if c<4096 else 0),reverse=1)
def E(e,f,b,a,g,l,O,n,i,h):
 global G;G+=1
 if G>F:raise StopIteration
 K=M if a==Y else-M
 if g>=40:return K
 c=X+h;q=R&~(e|f);p=e&b;y=P(e,f,b,a,q)
 if O<=0 and not y:
  if not(e>>4|e>>5|p<<4|p<<5 if a else e<<4|e<<5|p>>4|p>>5)&q:return-30000+h
  return K if c>=H else S(a,g,K,c,l)
 s=O>0 and c<360;u=0
 if s:
  C=e|f<<36|b<<72|a<<108|g*(g>19 or l>>352<=5)<<109;T=I.get(C)
  if T:
   j,d,Q,u=T;Q+=-h if Q>=7000 else h if Q<=-7000 else 0
   if j>=O and(d==0 or d==1 and Q>=i or d==2 and Q<=n):return Q
 j=None
 if 0<O<=2 and i==n+1 and abs(i)<7500 and not y and(e>>4|e>>5|p<<4|p<<5 if a else e<<4|e<<5|p>>4|p>>5)&q:
  j=S(a,g,K,c,l)
  if j-90*O>=i:return j-90*O
  if O==1 and j+150<=n:return j
 o=U(e,f,b,a,y)
 if not o:return-30000+h
 if c>=H:return K
 c=len(o)
 if c>1:V(o,b,a,u)
 if s and not u and O>=4 and c>1:O-=1
 k=max(0,O-(c>1));m=-B;q=o[0];J=n;D=[]
 for t,c in enumerate(o):
  p=c<4096 and(A[c&63]&b or(c>>6>4 if a else c>>6<33))
  if t>0 and j is not None and p and j+90*O<=n:continue
  r=Z(e,f,b,a,g,l,c)
  if t==0:v=-E(*r,k,-i,-n,h+1)
  else:
   y=p and O>=3 and t>=3;v=-E(*r,k-y,-n-1,-n,h+1)
   if v>n and(y or i>n+1):v=-E(*r,k,-i,-n,h+1)
  if v>m:
   m,q=v,c
   if v>n:n=v
   if n>=i:
    if O>0 and p:
     w=O*O;u=min(w,400);d=N[a];d[c]+=u-d[c]*u//1024;x=w>>1
     for z in D:d[z]-=x+d[z]*x//1024
    break
  D.append(c)
 if s:b=m+(h if m>=7000 else-h if m<=-7000 else 0);a=2 if m<=J else 1 if m>=i else 0;I[C]=O,a,b,q
 return m
def Z(e,f,b,a,g,l,c):
 h=A[m:=c&63];i=A[n:=c>>6&63];d=h&b>0;k=d or i&J[a]>0;x=c>>12;c=x;j=l+D[a*2+k][n]-D[a*2+d][m]
 while c:s=c&-c;c^=s;j-=D[(1-a)*2+(s&b>0)][C(s)]
 return f&~x,e^h^i,(b^h*d|i*k)&~x,1-a,0 if x else g+1,j
def b(z,y,L):
 global G,F,X;G=0;F=L;X=y;k,j,b,a,g=z;l=d(k,j,b);e,f=(j,k)if a else(k,j);i={C(c[0])|C(c[1])<<6|c[2]<<12:c for c in U(e,f,b,a)};o=list(i);x=e|f<<36|b<<72|a<<108|g*(g>19 or l>>352<=5)<<109;T=I.get(x);u=T[3]if T and T[3]in i else 0;V(o,b,a,u);m=o[0];W=q=s=0
 for J in range(1,41):
  h,M=(-B,B)if J<4 else(W-22,W+22);H=p=0
  try:
   while 1:
    n=h;H=0
    for t,c in enumerate(o):
     r=Z(e,f,b,a,g,l,c)
     if t==0:v=-E(*r,J-1,-M,-n,1)
     else:
      v=-E(*r,J-1,-n-1,-n,1)
      if n<v<M:v=-E(*r,J-1,-M,-n,1)
     if v>n:
      n=v;H=c
      if n>=M:break
    if n<=h and h>-B:
     if J>=5:F=L*3//2
     h=-B;continue
    if n>=M and M<B:
     if H:p=H;o.remove(H);o.insert(0,H)
     M=B;continue
    break
  except StopIteration:m=H or p or m;break
  m=H;W=n;o.remove(m);o.insert(0,m)
  if abs(n)>=29000 or J>=4 and abs(n)>=7500:break
  w=m==q and W>=s-25
  if J>=5:F=L if w else L*3//2
  if G>=F*48//100 and w:break
  q,s=m,W
 return i[m],G
def T(b,a):return json.load(i.urlopen(i.Request(os.getenv('MAKEFUN_ENV_URL','')+b,json.dumps(a).encode(),{'content-type':'application/json'}),timeout=60))
def e():
 global Y,M,H;gc.disable();e=23500000;g=None
 while 1:
  B=T('/game',{})
  if B['status']=='done':return
  if B['game']!=g:g=B['game'];c=0;Y=B['colour']!='black';M=20 if B['handicap']else-25;H=B['max_plies'];A=max(1,B['games']-B['game']+1);f=e//A
  while B['status']=='your_move':
   S=B['legal_moves']
   if len(S)==1:d=S[0]
   else:L=max(2000,min(200000,e-(A-1)*30000,max(4000,f*(4-(len(S)==2))//(4*max(8,26-c)))));m,i=b(a(B['position']),B['plies'],L);e-=i;f-=i;c+=1;d=''.join(map(h.get,m[3]))
   if d not in S:d=S[0]
   B=T('/move',{'game':B['game'],'move':d})
  I.clear();N[:]=[[0]*2341,[0]*2341]
e()