import gc,json,os,struct,urllib.request as K;b=9**9;y=int.bit_count;c=int.bit_length;a=[0]+[1<<i for i in range(36)];I='WWVWTSTSTTSRTSTSSSRSSTTSUSRSVWVUVVTUTUSTSSTTSSSSSSSSSTSSSSSQLMOTTRSSTSTUSTRRURSSQTTRQRRUTQRQSRTSTSSSTSSTTSTSSSTUSTSUSTUSSRRSQRSSRSSSPRTURRSTPQVSSQSTQRQQRQQRRRRRRRRTRQSSRRTVQSUUQTVVUUTSRUTTURSRUTRSWURSWVTRYTSROPPRUSTSTTSTTUTTUTTSUTUTTTTSTTSTQRRSRTTTRSSSRRVTRSTVPVUURSTTRRSSRSTSQSSSRSTTQTTUSUTURSTTRSUVUSSSSSTSTTTSTSTSSSTOVTRSWRLVSSVTUSTSTTSSTSSSSVRRURPSTSRSTSRSTUTSSTRTTTTSSUT[ORPOSSTURSSRSTTTTTTTTSTSTUSSSTUQSUSURSTURRURRRRSTSTSSSUTRSQYOSWRPSRUPSTPUTRRSSSTSTTSSTUUSRTWRRSSTSSSSSSTTVVTRRRSSRRRRRSTTOQSQQSXUUUTTUTSTTTSSTTSSTSSSRTSSSTSRSSSSSTRRSSTSSTSSSTRRTTTRRRRQOQSSOVRVVUSRSRRRQSRRRSSRRSSRSSSSRSTSSSSTVUTSRSTSSSRSRTRTTSSTSRSTSSSSTVVSTSURTSSSSSSRTSSTRTRTTRSTRRSMMNQUQRSSQTWURSTSSTUUSSTRSRSTSPRUPRTURRSTRSVSRTTRSVVRSTSRVVSPUSRQQRSSROSRQVTSRTSPUTSQQQRRSRQSRSRRTRSRRSTRRSSRRRSRPRSRQRSQQRURRQSUTVTVWVSUXSTSTSSPSPSQQRSTSUSRTTSTSSTTTSSUSSUTTTTTTSSTTUSSTSUSSSTSTUVRUWTSVVPQUUUSSRSSTSSTSTTSTTUVTSSTTTTSUUTSWTSSRSTSSRSUUTSSSQRTONSTQPRSQRUVVVSRRRRSQQSQPSTRPQSRQTUTTTUSTTTSTUVQTSURRSSRSUUSSSTSTTTSSSSTVVUTTTSRTTSSURTRSSSSSTSSSSSSRTSLOOTRRSRSSTWSSSTRTUVSSSTQTTTQQQPRTRSTSSRTRRSUQSRQSURQSTTRTSTUWRKXSSUUSTTSSTQSSSSTTRRSTTSTTSSTTSSUTSSUTRSTTSRUSRSTSSSTRRSORUYNRURQUSTRSUTSTSSSRSTRTTTRSUSRTTTQTSSRTSTQTUSRTSTRTTSSSTSSTQTTSURRRSTSRTTTSSTTUSUSTSSRSSTSRTSRRRTSSSSTSTTSSTTTSSTUTTVQRQSSQSQQQRTVOSTQRUWUSUTTVUSSUTRUTSRSUTRSTSSTSSSRTSSSSSSRTSSUQSTSTSSTRUSRSSRSQRSQRTURTTSSRTSRSSTTSSTSSSTSTSTSSSSSRTSRSTQSTUSSTTTSRRSQRRTPQTVPNQTMTTWWYYUQTTTSSSSRSSSSRRSRTRSRRSSSRTSqhfeNPPPRQPTRSTTTPRPOQSYQWVUwihiSVTSRUSRRUSQRSSQQTSOORRTPQSM6HHIQXVSURQNPSSTSWRQQPRULOPUXSXSLRRTROQRQPUSRRRUQSRURTTURSTX';i=400;e={};q=[[0]*2341,[0]*2341];p=[[0,0]for i in range(128)];A=n=h=g=z=0
def C(a):
 C=a.split();E=F=x=0
 for D,M in zip(r,C[0]):E|=(M in 'bB')<<D;F|=(M in 'wW')<<D;x|=(M in 'BW')<<D
 return E,F,x,C[1]!='b',int(C[2])
def s(z,A,x,w,L):K=z&x;C=(L>>4&A)>>4|(L>>5&A)>>5;E=(L<<4&A)<<4|(L<<5&A)<<5;return z&E|K&C if w else z&C|K&E
def t(h,D,b,g,f,T,a,n,w,W):
 d=0
 for r,q,c in o[w][b][h]:
  if r&g and q&f:
   d=1;e=n+(q,)if n else None
   if not b and q&k[w]:W.append((n[0],q,T|r,e)if n else a|c<<6|(T|r)<<12)
   else:t(c,q,b,g&~r,(f|D|r)&~q,T|r,a,e,w,W)
 if not d and T:W.append((n[0],D,T,n)if n else a|h<<6|T<<12)
def w(z,A,x,w,S=None):
 L=j&~(z|A);e=S is None
 if e:S=s(z,A,x,w,L)
 W=[]
 if S:
  while S:D=S&-S;S^=D;t(c(D),D,D&x>0,A,L|D,0,c(D),(D,)if e else None,w,W)
  return W
 K=z&x;d=1-2*w
 for f,R in(z,4*d),(z,5*d),(K,-4*d),(K,-5*d):
  b=(f<<R if R>0 else f>>-R)&L if f else 0
  while b:N=b&-b;b^=N;W.append(65*c(N)-R)
 if e:return[(a[y&63],a[y>>6],0,(a[y&63],a[y>>6]))for y in W]
 return W
r=[i for i in range(36)if i%9-4];J={1<<r[i]:'abcdefgh'[2*(i%4)+i//4%2]+str(i//4+1)for i in range(32)};j=66567790575;k=15<<32,15
def E():
 u=iter(I);d=[]
 for h in range(13):
  b=[0]*132
  for C in range(128):
   if 27<C<32 or 63<C<68:continue
   b[C]=(b[C-4]+b[C-1]>>1)+ord(next(u))-83
  d.append(b)
 t,m=d[:12],d[12];o=[-2,5,-4,-18,28,8,7,20,4,-2,9,15];c=[117,-67,120,137,-45,812,-73,56,551,-102,67,-70,-107,64,-111,-143,49,-856,64,-57,-524,108,-78,67];k=[sum(t[h][C]<<8*h for h in range(12))for C in range(128)];i=sum(128+o[h]<<8*h for h in range(12));n=i+(i<<96)+(2048<<192)+(2048<<208);l=[[0]*37 for w in range(4)]
 for O,D in enumerate(r):
  for f in range(4):C=f*32+O;l[f][D+1]=k[C]+(k[C^95]<<96)+(m[C]<<192)+(m[C^95]<<208)+(1<<224)
 p=[0]*128+[*range(24)]+[24]*104;q=tuple((eval('lambda t,L=L:('+'+'.join(f'L[{h}][t[{h}]]'for h in range(24)if F[h])+f')//24+4*t[{24+e}]-8189',{'L':[[B*g for B in p]for g in F]})for e,F in enumerate((c,c[12:]+c[:12]))));s=[[[tuple((a[D+R+1],a[D+2*R+1],D+2*R+1)for R in((4,5,-4,-5)if e==0 else(-4,-5,4,5))[:4 if v else 2]if 0<=D+2*R<36 and a[D+R+1]&j and a[D+2*R+1]&j)for D in range(-1,36)]for v in(0,1)]for e in(0,1)];return n,l,q,s
H=struct.Struct('<24B2HB').unpack;l,d,m,o=E()
def F(E,F,x):
 a=l
 for f,v in(0,E&~x),(1,E&x),(2,F&~x),(3,F&x):
  b=d[f]
  while v:N=v&-v;v^=N;a+=b[c(N)]
 return a
def u(w,B,X,c,G):b=m[w](H(G.to_bytes(29,'little')));a=min(40-B,i-c);return X+(b-X)*a//20 if a<20 else b
def x(J,x,w,P,d=0,e=0):c=k[w];Z=q[w];J.sort(key=lambda b:(y(b>>12)+y(b>>12&x)<<15)+((not a[b&63]&x and a[b>>6&63]&c>0)<<14)+((b==P)<<20)+((b==d)<<13)+((b==e)<<12)+(Z[b]if b<4096 else 0),reverse=1)
def f(k,F,C,l,D,G,V,I,r,m):
 global h;h+=1
 if h>g:raise StopIteration
 X=n if l==A else-n
 if D>=40:return X
 t=z+m;L=j&~(k|F);K=k&C;S=s(k,F,C,l,L)
 if V<=0 and not S:
  if not(k<<4|k<<5|K>>4|K>>5 if l==0 else k>>4|k>>5|K<<4|K<<5)&L:return-30000+m
  return X if t>=i else u(l,D,X,t,G)
 aa=V>0 and t<360;P=0
 if aa:
  c=k|F<<36|C<<72|l<<108|D*(D>19 or G>>224<=5)<<109;U=e.get(c)
  if U:
   am,N,v,P=U;v+=-m if v>=7000 else m if v<=-7000 else 0
   if am>=V and(N==0 or N==1 and v>=r or N==2 and v<=I):return v
 o=None
 if 0<V<=2 and r==I+1 and abs(r)<7500 and not S and(k<<4|k<<5|K>>4|K>>5 if l==0 else k>>4|k>>5|K<<4|K<<5)&L:
  o=u(l,D,X,t,G)
  if o-90*V>=r:return o-90*V
  if V==1 and o+150<=I:return o
 J=w(k,F,C,l,S)
 if not J:return-30000+m
 if t>=i:return X
 T=len(J);d,ag=p[m]
 if T>1:x(J,C,l,P,d,ag)
 if aa and not P and V>=4 and T>1:V-=1
 R=max(0,V-(T>1));W=m+1;H=-b;ab=J[0];al=I;ak=[]
 for O,y in enumerate(J):
  Y=y<4096 and(a[y&63]&C or(y>>6<33 if l==0 else y>>6>4));af=y==d or y==ag
  if O>0 and o is not None and Y and not af and o+90*V<=I:continue
  M=B(k,F,C,l,D,G,y)
  if O==0:Q=-f(*M,R,-r,-I,W)
  else:
   ai=1+(V>=5 and O>=6)if V>=3 and O>=3 and Y and not af else 0;Q=-f(*M,R-ai,-I-1,-I,W)
   if Q>I and(ai or r>I+1):Q=-f(*M,R,-r,-I,W)
  if Q>H:
   H,ab=Q,y
   if Q>I:I=Q
   if I>=r:
    if V>0 and Y:
     ad=V*V;ac=min(ad,400);Z=q[l];Z[y]+=ac-Z[y]*ac//1024;ah=ad>>1
     for aj in ak:Z[aj]-=ah+Z[aj]*ah//1024
     E=p[m]
     if E[0]!=y:E[1]=E[0];E[0]=y
    break
  ak.append(y)
 if aa:
  an=H+(m if H>=7000 else-m if H<=-7000 else 0);ae=2 if H<=al else 1 if H>=r else 0
  if not U or V>U[0]or V==U[0]and(ae==0 or U[1]!=0):e[c]=V,ae,an,ab
 return H
def B(z,A,x,w,B,G,g):
 i=g&63;n=g>>6&63;C=a[i];b=a[n];f=C&x>0;l=f or b&k[w]>0;m=w*2;h=G+d[m+l][n]-d[m+f][i];j=x^C*f|b*l
 if g<4096:return A,z^C^b,j,1-w,B+1,h
 T=g>>12;e=T;o=(1-w)*2
 while e:N=e&-e;e^=N;h-=d[o+(N&x>0)][c(N)]
 return A&~T,z^C^b,j&~T,1-w,0,h
def D(L,K,Y):
 global h,g,z;h=0;g=Y;z=K
 if len(e)>1<<20:e.clear()
 for D in p:D[:]=0,0
 E,q,a,d,j=L;G=F(E,q,a);n,A=(E,q)if d==0 else(q,E);J=w(n,A,a,d);o={c(y[0])|c(y[1])<<6|y[2]<<12:y for y in J};J=list(o);C=n|A<<36|a<<72|d<<108|j*(j>19 or G>>224<=5)<<109;U=e.get(C);P=U[3]if U and U[3]in o else 0;x(J,a,d,P);H,u=J[0],0;s=t=0
 for l in range(1,41):
  i,m=(-b,b)if l<4 else(u-22,u+22);k=r=0
  try:
   while 1:
    I=i;k=0
    for O,y in enumerate(J):
     M=B(n,A,a,d,j,G,y)
     if O==0:Q=-f(*M,l-1,-m,-I,1)
     else:
      Q=-f(*M,l-1,-I-1,-I,1)
      if I<Q<m:Q=-f(*M,l-1,-m,-I,1)
     if Q>I:
      I=Q;k=y
      if I>=m:break
    if I<=i and i>-b:
     if l>=5:g=Y*3//2
     i=-b;continue
    if I>=m and m<b:
     if k:r=k;J.remove(k);J.insert(0,k)
     m=b;continue
    break
  except StopIteration:H=k or r or H;break
  H=k;u=I;J.remove(H);J.insert(0,H)
  if abs(I)>=29000 or l>=4 and abs(I)>=7500:break
  v=H==s and u>=t-25
  if l>=5:g=Y if v else Y*3//2
  if h>=g*48//100 and v:break
  s,t=H,u
 return o[H],h
def v(b,a):return json.load(K.urlopen(K.Request(os.getenv('MAKEFUN_ENV_URL','')+b,json.dumps(a).encode(),{'content-type':'application/json'}),timeout=60))
def G():
 global A,n,i;gc.disable();d=23500000;g=None
 while 1:
  b=v('/game',{})
  if b['status']=='done':return
  if b['game']!=g:g=b['game'];y=0;A=b['colour']!='black';n=20 if b['handicap']else-25;i=b['max_plies'];a=max(1,b['games']-b['game']+1);f=d//a
  while b['status']=='your_move':
   s=b['legal_moves']
   if len(s)==1:c=s[0]
   else:Y=max(2000,min(200000,d-(a-1)*30000,max(4000,f*(4-(len(s)==2))//(4*max(8,26-y)))));H,h=D(C(b['position']),b['plies'],Y);d-=h;f-=h;y+=1;c=''.join(map(J.get,H[3]))
   if c not in s:c=s[0]
   b=v('/move',{'game':b['game'],'move':c})
  e.clear();q[:]=[[0]*2341,[0]*2341]
G()