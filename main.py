# Tiny checkers engine for make.fun tiny-checkers-01: alpha-beta negamax with
# capture extension, transposition table, history ordering and a fixed node
# budget per move (deterministic: no clock, no randomness). MIT licensed.
import json,os,urllib.request as U
E=os.environ['MAKEFUN_ENV_URL']
def P(p,b):
 r=U.Request(E+p,json.dumps(b).encode(),{'content-type':'application/json'})
 return json.load(U.urlopen(r))
S=[];Q={}
for i in range(32):
 r=i//4;S+=[(i%4*2+r%2,r)]
for i,(f,r) in enumerate(S):Q[f,r]=i
DD=((-1,1),(1,1),(-1,-1),(1,-1))
N=[[Q.get((f+a,r+b),-1)for a,b in DD]for f,r in S]
J=[[Q.get((f+2*a,r+2*b),-1)for a,b in DD]for f,r in S]
NM=['abcdefgh'[f]+str(r+1)for f,r in S]
DR={'b':(0,1),'w':(2,3),'B':(0,1,2,3),'W':(0,1,2,3)}
OP={'b':'wW','w':'bB'}
def G(B,s):
 o=OP[s];C=[];M=[]
 for i in range(32):
  p=B[i]
  if p.lower()!=s:continue
  for d in DR[p]:
   n=N[i][d]
   if n<0:continue
   if B[n]=='.':
    if not C:M+=[([i,n],[])]
   elif B[n]in o and J[i][d]>=0 and B[J[i][d]]=='.':X(B,p,i,[i],[],C,o)
 return C or M
def X(B,p,i,pt,cp,C,o):
 f=0
 if not(p=='b'and i>27 or p=='w'and i<4):
  for d in DR[p]:
   n=N[i][d];j=J[i][d]
   if n>=0 and j>=0 and B[n]in o and n not in cp and(B[j]=='.'or j==pt[0]or j in cp):
    f=1;X(B,p,j,pt+[j],cp+[n],C,o)
 if not f and cp:C+=[(pt,cp)]
def A(B,m):
 B=B[:];pt,cp=m;p=B[pt[0]];B[pt[0]]='.'
 for c in cp:B[c]='.'
 e=pt[-1]
 if p=='b'and e>27:p='B'
 if p=='w'and e<4:p='W'
 B[e]=p;return B
CT=[(3-abs(3.5-f))+(3-abs(3.5-r))for f,r in S]
MB=[0]*32;MW=[0]*32
for i,(f,r) in enumerate(S):
 MB[i]=r*r//2+(i in(1,2))*12+(i==3)*6+(2<f<5)*3+(f in(0,7))*-2
 j=31-i;MW[j]=MB[i]
def V(B,s):
 v=m=k=0;bk=[];wk=[];ap=[]
 for i in range(32):
  p=B[i]
  if p=='.':continue
  if p=='b':v+=100+MB[i];m+=1
  elif p=='w':v-=100+MW[i];k+=1
  elif p=='B':v+=140+CT[i]*2;m+=1;bk+=[i]
  else:v-=140+CT[i]*2;k+=1;wk+=[i]
 if v>60 or v<-60:
  v=v*24//(m+k)
  K,O=(bk,'wW')if v>0 else(wk,'bB')
  d=0
  for i in K:
   f,r=S[i]
   d-=min([max(abs(f-S[j][0]),abs(r-S[j][1]))for j in range(32)if B[j]in O]or[0])
  v+=d*2 if v>0 else -d*2
 return v if s=='b'else -v
T={};H={};n=0;Z=15
def F(B,s,c,d,a,b,h):
 global n
 n+=1
 if n>L:raise KeyError
 if c>=40:return(-Z if s==RS else Z)
 M=G(B,s)
 if not M:return-9999+h
 t=OP[s][0];cap=M[0][1]
 if d<=0 and not cap:return V(B,s)*(60-c)//60
 if len(M)==1:d+=1
 k=''.join(B)+s;e=T.get(k);a0=a
 if e:
  ed,ev,ef,em=e
  if ed>=d and c<20:
   if ef==0:return ev
   if ef==1 and ev>=b:return ev
   if ef==2 and ev<=a:return ev
  M.sort(key=lambda m:(m!=em,-H.get((m[0][0],m[0][-1]),0)))
 else:M.sort(key=lambda m:-H.get((m[0][0],m[0][-1]),0))
 bv=-99999;bm=M[0]
 for m in M:
  v=-F(A(B,m),t,0 if m[1]else c+1,d-1,-b,-a,h+1)
  if v>bv:bv=v;bm=m
  if v>a:a=v
  if a>=b:
   if not cap:z=(m[0][0],m[0][-1]);H[z]=H.get(z,0)+d*d
   break
 T[k]=(d,bv,0 if a0<bv<b else 1 if bv>=b else 2,bm);return bv
def R(B,s,c,lg,bud):
 global n,L,RS
 RS=s
 M=G(B,s);mv=[m for m in M if''.join(NM[x]for x in m[0])in lg]or M
 if len(mv)==1:return mv[0]
 n=0;L=bud;best=mv[0];d=1;t=OP[s][0]
 while d<60:
  try:
   a=-99999;bm=mv[0]
   for m in mv:
    v=-F(A(B,m),t,0 if m[1]else c+1,d-1,-99999,-a,1)
    if v>a:a=v;bm=m
   best=bm;mv.remove(bm);mv.insert(0,bm)
   if a>9000:break
  except KeyError:break
  d+=1
 return best
bank=20000000
while 1:
 g=P('/game',{})
 if g['status']=='done':break
 T={};H={};gl=g['games']-g['game']+1
 while g['status']=='your_move':
  ps=g['position'].split();B=list(ps[0]);s=ps[1];c=int(ps[2])
  m=R(B,s,c,g['legal_moves'],min(bank//(gl*30+1),300000));bank-=n
  g=P('/move',{'game':g['game'],'move':''.join(NM[x]for x in m[0])})
