import gc,json,os,struct,urllib.request as i;B=9**9;W=int.bit_count;C=int.bit_length;A=[0,*(1<<i for i in range(36))];g='887854545543545444344554643478767756564544554444444445444442-.0553445456453363442553233652324354544454455454445645464564433423443444135633451274424523223223333333353244335724662577665436556343653486348753:5430113645455455655655465655554554523343555344433753457176634553344345424443455255646563455346764444454555454544450753483-744756454554454444733631454345434565445355554465<03104456344345555555545456444562464634563363333454544465342:04831436145165334445455445664358334454444445577533344333334550242249666556545554455445444354445434444453344544544453355533332024407377643433324333443344344443454444576543454443435355445434544445774546354444443544535355345334../262344258634544566445343454136135633453474355347734543774164322344304327543541654222334324343353433453344333431343234223633246575787469454544141422345464355454455544644655555544556445464445456736854771266644344544545545567544555546654854434544346654442350/45213423677743333422421453124325655564555456725463344346644454555444457765554355446353444445444444354-00533434458444535674445255522213534544353346243246324553545683,94466455445244445533455455445544654465345543643454445334036:/3632645346545444345355534643555254435452564354535544454452554633345435554455646454434454354333544445455445554456557232442422235704523686465576446536543465345445444354444443544624545445364344342342356355443543445544544454545444443543452456445554334233512571/25.5588::62555444434444334353433444354RIGF/111321534555131024:2876XJIJ475436433642344225400335124.445444444444334545444445444444444444444443544445443455555446';H=400;I={};N=[[0]*2341,[0]*2341];Y=M=G=F=X=0
def a(a):
 h=a.split();j=l=b=0
 for i,r in zip(O,h[0]):j|=(r in 'bB')<<i;l|=(r in 'wW')<<i;b|=(r in 'BW')<<i
 return j,l,b,h[1]!='b',int(h[2])
def P(e,f,b,a,q):p=e&b;h=(q>>4&f)>>4|(q>>5&f)>>5;j=(q<<4&f)<<4|(q<<5&f)<<5;return e&j|p&h if a else e&h|p&j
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
 q=iter(g);b=[]
 for E in range(13):
  V=[0]*132
  for h in range(128):
   if 27<h<32 or 63<h<68:continue
   V[h]=(-V[h^95]if E==12 and h>=64 else V[h-4]+V[h-1]>>1)+ord(next(q))-52
  b.append(V)
 o,f=b[:12],b[12];k=[-2,5,-4,-18,28,8,7,20,4,-2,9,15];a=[117,-67,120,137,-45,812,-73,56,551,-102,67,-70,-107,64,-111,-143,49,-856,64,-57,-524,108,-78,67];d=[sum(o[E][h]<<8*E for E in range(12))for h in range(128)];c=sum(128+k[E]<<8*E for E in range(12));j=c+(c<<96)+(134219776<<192);e=[[0]*37 for u in range(4)]
 for t,i in enumerate(O):
  for D in range(4):h=D*32+t;e[D][i+1]=d[h]+(d[h^95]<<96)+(f[h]<<192)+(f[h^95]<<208)+(1<<224)
 m=[0]*128+[*range(24)]+[24]*104;n=tuple(eval('lambda t,L=L:('+'+'.join(f'L[{E}][t[{E}]]'for E in range(24))+f')//24+4*t[{24+r}]-8189',{'L':[[p*s for p in m]for s in l]})for r,l in enumerate((a,a[12:]+a[:12])));return j,e,n
f=struct.Struct('<24B2HB').unpack;K,D,L=c()
def d(j,l,b):
 a=K
 for d,X in enumerate((j&~b,j&b,l&~b,l&b)):
  c=D[d]
  while X:s=X&-X;X^=s;a+=c[C(s)]
 return a
def S(a,g,K,c,k):b=L[a](f(k.to_bytes(29,'little')));A=min(40-g,H-c);return K+(b-K)*A//20 if A<20 else b
def V(o,b,a,u):e=J[a];d=N[a];o.sort(key=lambda c:(W(c>>12)+W(c>>12&b)<<15)+((not A[c&63]&b and A[c>>6&63]&e>0)<<14)+((c==u)<<20)+(d[c]if c<4096 else 0),reverse=1)
def E(e,f,b,a,g,k,O,n,i,h):
 global G;G+=1
 if G>F:raise StopIteration
 K=M if a==Y else-M
 if g>=40:return K
 c=X+h;q=R&~(e|f);p=e&b;y=P(e,f,b,a,q)
 if O<=0 and not y:
  if not(e>>4|e>>5|p<<4|p<<5 if a else e<<4|e<<5|p>>4|p>>5)&q:return-30000+h
  return K if c>=H else S(a,g,K,c,k)
 s=O>0 and c<360;u=0
 if s:
  C=e|f<<36|b<<72|a<<108|g*(g>19 or k>>224<=5)<<109;T=I.get(C)
  if T:
   j,d,Q,u=T;Q+=-h if Q>=7000 else h if Q<=-7000 else 0
   if j>=O and(d==0 or d==1 and Q>=i or d==2 and Q<=n):return Q
 j=None
 if 0<O<=2 and i==n+1 and abs(i)<7500 and not y and(e>>4|e>>5|p<<4|p<<5 if a else e<<4|e<<5|p>>4|p>>5)&q:
  j=S(a,g,K,c,k)
  if j-90*O>=i:return j-90*O
  if O==1 and j+150<=n:return j
 o=U(e,f,b,a,y)
 if not o:return-30000+h
 if c>=H:return K
 c=len(o)
 if c>1:V(o,b,a,u)
 if s and not u and O>=4 and c>1:O-=1
 l=max(0,O-(c>1));m=-B;q=o[0];J=n;D=[]
 for t,c in enumerate(o):
  p=c<4096 and(A[c&63]&b or(c>>6>4 if a else c>>6<33))
  if t>0 and j is not None and p and j+90*O<=n:continue
  r=Z(e,f,b,a,g,k,c)
  if t==0:v=-E(*r,l,-i,-n,h+1)
  else:
   y=p and O>=3 and t>=3;v=-E(*r,l-y,-n-1,-n,h+1)
   if v>n and(y or i>n+1):v=-E(*r,l,-i,-n,h+1)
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
def Z(e,f,b,a,g,k,c):
 h=A[m:=c&63];i=A[n:=c>>6&63];d=h&b>0;l=d or i&J[a]>0;x=c>>12;c=x;j=k+D[a*2+l][n]-D[a*2+d][m]
 while c:s=c&-c;c^=s;j-=D[(1-a)*2+(s&b>0)][C(s)]
 return f&~x,e^h^i,(b^h*d|i*l)&~x,1-a,0 if x else g+1,j
def b(z,y,L):
 global G,F,X;G=0;F=L;X=y;j,l,b,a,g=z;k=d(j,l,b);e,f=(l,j)if a else(j,l);i={C(c[0])|C(c[1])<<6|c[2]<<12:c for c in U(e,f,b,a)};o=list(i);x=e|f<<36|b<<72|a<<108|g*(g>19 or k>>224<=5)<<109;T=I.get(x);u=T[3]if T and T[3]in i else 0;V(o,b,a,u);m=o[0];W=q=s=0
 for J in range(1,41):
  h,M=(-B,B)if J<4 else(W-22,W+22);H=p=0
  try:
   while 1:
    n=h;H=0
    for t,c in enumerate(o):
     r=Z(e,f,b,a,g,k,c)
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