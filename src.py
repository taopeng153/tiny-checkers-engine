import json as J,os,sys,urllib.request as u
U=os.environ.get('MAKEFUN_ENV_URL') or sys.exit(1)
B=15000;N=0;TT={};KL=[[0,0] for _ in range(128)];HS=[[0]*1024 for _ in range(2)]
BP=[];WP=[]
class X(Exception):pass
# square i: rank i//4, file (i%4)*2+(i//4)%2. NB[i][d]=(mid,land) for
# dirs (-1,+1),(+1,+1),(-1,-1),(+1,-1); -1 off board.
def S2(f,r):return -1 if f<0 or f>7 or r<0 or r>7 else r*4+(f-(r&1))//2
NB=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 NB.append([(S2(f+a,r+b),S2(f+2*a,r+2*b)) for a,b in((-1,1),(1,1),(-1,-1),(1,-1))])
MR=[S2(7-((i%4)*2+(i//4)%2),7-i//4) for i in range(32)]
# piece-square tables, black perspective: house values (man advance +
# centre, back-rank; king centralisation). Man 100, king 130.
A=[0,0,2,4,7,11,16,0]
MP=[];KP=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 m=A[r]
 if 2<=r<=5 and 2<=f<=5:m+=3
 if f==0 or f==7:m-=1
 if r==0:m+=8 if f in(2,6) else 4 if f==4 else 0
 MP.append(m)
 KP.append(3*(min(f,7-f)+min(r,7-r))-6)
def E(b,s):
 # material (man 100, king 130) + PST, plus the house trade term: the side
 # ahead in material gets more ahead as pieces come off (converts wins).
 t=0;m=0
 for q in BP:
  if b[q]==1:t+=100+MP[q];m+=100
  else:t+=130+KP[q];m+=130
 for q in WP:
  if b[q]==-1:t-=100+MP[MR[q]];m-=100
  else:t-=130+KP[MR[q]];m-=130
 t+=m*(24-len(BP)-len(WP))//96
 return t if s>0 else -t
def JM(b,s,q,p,pa,ca,cv,out):
 # recursive jumps from q; pa path, ca captured (sq,piece), cv capture score.
 m=p==1 or p==-1;mv=0
 for d in range(4):
  if m and (d<2)!=(s>0):continue
  x,y=NB[q][d]
  if x>=0 and y>=0 and b[x]*s<0 and b[y]==0:
   mv=1;v=b[x];b[x]=0;b[q]=0;b[y]=p
   if m and y//4==(7 if s>0 else 0):out.append((pa+(y,),ca+((x,v),),cv+100*(1 if v==1 or v==-1 else 2)+50))
   else:JM(b,s,y,p,pa+(y,),ca+((x,v),),cv+100*(1 if v==1 or v==-1 else 2),out)
   b[x]=v;b[y]=0;b[q]=p
 if not mv and len(pa)>1:out.append((pa,ca,cv))
def CP(b,s):
 # one scan: (captures, quiet moves). Captures if any (full recursion only
 # then); else the quiet moves collected on the same pass.
 L=BP if s>0 else WP;qm=[]
 for q in L:
  p=b[q];m=p==1 or p==-1
  for d in range(4):
   if m and (d<2)!=(s>0):continue
   x,y=NB[q][d]
   if x>=0 and y>=0 and b[x]*s<0 and b[y]==0:
    cp=[]
    for q2 in L:JM(b,s,q2,b[q2],(q2,),(),0,cp)
    return cp,qm
   if x>=0 and b[x]==0:qm.append(((q,x),(),0))
 return [],qm
def G(b,s):
 c,q=CP(b,s)
 return c if c else q
def DO(b,m):
 pa,ca,cv=m;p=b[pa[0]];b[pa[0]]=0
 L=BP if p>0 else WP;L[L.index(pa[0])]=pa[-1]
 for c,v in ca:
  b[c]=0;(WP if p>0 else BP).remove(c)
 q=pa[-1]
 b[q]=2*(1 if p>0 else -1) if (p==1 or p==-1) and q//4==(7 if p>0 else 0) else p
 return p
def UN(b,m,p):
 pa,ca,cv=m;b[pa[-1]]=0;b[pa[0]]=p
 L=BP if p>0 else WP;L[L.index(pa[-1])]=pa[0]
 for c,v in ca:
  b[c]=v;(WP if p>0 else BP).append(c)
def O(m,b,tm,pl):
 if m==tm:return 9000
 if m[2]:return 8000+m[2]
 if m in KL[pl]:return 7000
 return HS[0 if b[m[0][0]]>0 else 1][m[0][0]*32+m[0][-1]]
def Q(b,s,a,be,pl,nc):
 global N
 N+=1
 if N>B:raise X
 cp,qm=CP(b,s)
 if not cp:
  if not qm:return 0 if nc>=40 else -99999+pl
  return E(b,s)
 cp.sort(key=lambda m:-m[2])
 for m in cp:
  p=DO(b,m);v=-Q(b,-s,-be,-a,pl+1,0);UN(b,m,p)
  if v>a:a=v
  if a>=be:return be
 return a
def S(b,s,d,a,be,pl,nc):
 global N
 N+=1
 if N>B:raise X
 if d<=0:return Q(b,s,a,be,pl,nc)
 k=(tuple(b),s,nc if nc>=32 else 0)
 e=TT.get(k);tm=0
 if e and e[0]>=d:
  if e[1]==0:return e[2]
  if e[1]==1 and e[2]>=be:return e[2]
  if e[1]==2 and e[2]<=a:return e[2]
  tm=e[3]
 ms=G(b,s)
 if not ms:return 0 if nc>=40 else -99999+pl
 if len(ms)>1:ms.sort(key=lambda m:-O(m,b,tm,pl))
 a0=a;bv=-999999;bm=0;lk=0
 st=E(b,s)+120 if d==1 else -999999
 for m in ms:
  p=DO(b,m)
  n2=0 if m[1] else nc+1
  if n2>=40:v=0
  elif d==1 and not m[1] and st<=a and not(abs(p)==1 and (m[0][-1]//4==(7 if p>0 else 0))):
   UN(b,m,p);continue
  elif lk==0:v=-S(b,-s,d-1,-be,-a,pl+1,n2)
  else:
   v=-S(b,-s,d-1,-a-1,-a,pl+1,n2)
   if a<v<be:v=-S(b,-s,d-1,-be,-a,pl+1,n2)
  UN(b,m,p);lk+=1
  if v>bv:bv=v;bm=m
  if v>a:a=v
  if a>=be:
   if not m[1]:
    KL[pl][1]=KL[pl][0];KL[pl][0]=m
    HS[0 if b[m[0][0]]>0 else 1][m[0][0]*32+m[0][-1]]+=d*d
   break
 if lk==0:return st-120
 TT[k]=(d,1 if bv>=be else 0 if bv>a0 else 2,bv,bm)
 if len(TT)>200000:TT.clear()
 return bv
def R(b,s,nc):
 ms=G(b,s)
 if len(ms)==1:return ms[0]
 ms.sort(key=lambda m:-O(m,b,0,0))
 bm=ms[0];sc={}
 global N
 for d in range(1,99):
  N=0;a=-999999;be=999999;bv=-999999;mv=bm
  try:
   for i,m in enumerate(ms):
    p=DO(b,m)
    n2=0 if m[1] else nc+1
    if n2>=40:v=0
    elif i==0:v=-S(b,-s,d-1,-be,-a,1,n2)
    else:
     v=-S(b,-s,d-1,-a-1,-a,1,n2)
     if a<v<be:v=-S(b,-s,d-1,-be,-a,1,n2)
    UN(b,m,p);sc[m]=v
    if v>bv:bv=v;mv=m
    if v>a:a=v
    if a>=be:break
  except X:break
  bm=mv
  ms.sort(key=lambda m:-sc.get(m,-999999))
  if bv>90000:break
 return bm
def F(pos):
 global BP,WP
 p=pos.split();b=[0]*32;BP=[];WP=[]
 for i,c in enumerate(p[0]):
  b[i]=1 if c=='b' else 2 if c=='B' else -1 if c=='w' else -2 if c=='W' else 0
  if b[i]>0:BP.append(i)
  elif b[i]<0:WP.append(i)
 return b,1 if p[1]=='b' else -1,int(p[2]) if len(p)>2 else 0
def Y(m):
 s=''
 for q in m[0]:
  r=q//4;f=(q%4)*2+r%2;s+='abcdefgh'[f]+str(r+1)
 return s
def P(p,body):
 q=u.Request(U+p,data=J.dumps(body).encode(),headers={'content-type':'application/json'})
 try:
  with u.urlopen(q) as x:return J.load(x)
 except Exception as e:sys.exit(str(e))
if __name__=='__main__':
 while 1:
  g=P('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':
   b,s,nc=F(g['position'])
   m=R(b,s,nc)
   if m:g=P('/move',{'game':g['game'],'move':Y(m)})
   else:g=P('/resign',{'game':g['game']})
  print('game',g['game'],g['outcome'],g['reason'],'clock_left_ms',g.get('clock_left_ms'),file=sys.stderr)
 print('done',g.get('wins'),g.get('draws'),g.get('losses'),file=sys.stderr)
