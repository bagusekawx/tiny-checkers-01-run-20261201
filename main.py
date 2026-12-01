"""Quokka draughts: negamax alpha-beta, fixed nodes."""
import json,os,urllib.request as U
XY=[(s*2+(r%2),r) for r in range(8) for s in range(4)]
AT={(x,y):i for i,(x,y) in enumerate(XY)}
TAG=[chr(97+x)+str(y+1) for x,y in XY]
FOE={'b':'w','w':'b'}
D4=[(1,1),(-1,1),(1,-1),(-1,-1)]
def dirs(p,s):return D4 if p.isupper() else [(1,1 if s=='b' else -1),(-1,1 if s=='b' else -1)]
def jumps(g,a,s,path,out):
 x,y=XY[a];p=g[a];ext=0
 for dx,dy in dirs(p,s):
  m=AT.get((x+dx,y+dy));l=AT.get((x+2*dx,y+2*dy))
  if m is None or l is None:continue
  v=g[m]
  if v=='.' or v.lower()==s or g[l]!='.':continue
  ext=1;n=g[:];n[a]='.';n[m]='.'
  cr=(s=='b' and XY[l][1]==7) or (s=='w' and XY[l][1]==0)
  n[l]=s.upper() if cr else p
  if cr:out.append(path+[l])
  else:jumps(n,l,s,path+[l],out)
 if not ext and len(path)>1:out.append(path)
def moves(g,s):
 j=[]
 for i,p in enumerate(g):
  if p!='.' and p.lower()==s:jumps(g,i,s,[i],j)
 if j:return j
 st=[]
 for i,p in enumerate(g):
  if p=='.' or p.lower()!=s:continue
  x,y=XY[i]
  for dx,dy in dirs(p,s):
   t=AT.get((x+dx,y+dy))
   if t is not None and g[t]=='.':st.append([i,t])
 return st
def apply(g,path):
 n=g[:];p=n[path[0]];n[path[0]]='.'
 for a,b in zip(path,path[1:]):
  if abs(XY[a][0]-XY[b][0])==2:n[AT[((XY[a][0]+XY[b][0])//2,(XY[a][1]+XY[b][1])//2)]]='.'
 s=p.lower()
 if (s=='b' and XY[path[-1]][1]==7) or (s=='w' and XY[path[-1]][1]==0):p=s.upper()
 n[path[-1]]=p;return n
def ev(g,s):
 t=0
 for i,p in enumerate(g):
  if p=='.':continue
  x,y=XY[i];sg=1 if p.lower()==s else -1
  if p.isupper():v=300+(4-abs(3.5-x))*2
  else:
   a=y if p.lower()=='b' else 7-y
   v=100+a*7+(5 if 2<=x<=5 and 2<=y<=5 else 0)+(6 if a>=5 else 0)
  t+=sg*v
 return t
class Stop(Exception):pass
def search(g,s,d,al,be,tally,tab):
 tally[0]+=1
 if tally[0]>tally[1]:raise Stop
 ms=moves(g,s)
 if not ms:return -90000-d
 if d<=0:
  caps=[m for m in ms if abs(XY[m[0]][0]-XY[m[1]][0])==2]
  if not caps:return ev(g,s)
  best=-10**9
  for m in caps:
   sc=-search(apply(g,m),FOE[s],0,-be,-al,tally,tab)
   best=max(best,sc);al=max(al,best)
   if al>=be:break
  return best
 k=(''.join(g),s,d)
 if k in tab:return tab[k]
 ms.sort(key=lambda m:-(len(m)*10+(5 if g[m[0]].islower() and XY[m[-1]][1] in (0,7) else 0)))
 best=-10**9
 for m in ms:
  sc=-search(apply(g,m),FOE[s],d-1,-be,-al,tally,tab)
  best=max(best,sc);al=max(al,best)
  if al>=be:break
 tab[k]=best;return best
def pick(pos,legal):
 b=pos.split();g=list(b[0]);s=b[1]
 mine={''.join(TAG[i] for i in m):m for m in moves(g,s)}
 opts=[mine[x] for x in legal if x in mine]
 if not opts:return legal[0]
 if len(opts)==1:return ''.join(TAG[i] for i in opts[0])
 chosen=opts[0];tab={}
 for d in range(1,15):
  tally=[0,16000];al=-10**9;best=-10**9;bm=chosen
  try:
   for m in opts:
    sc=-search(apply(g,m),FOE[s],d-1,-10**9,-al,tally,tab)
    if sc>best:best=sc;bm=m
    al=max(al,best)
  except Stop:break
  chosen=bm
  if tally[0]>8000:break
 return ''.join(TAG[i] for i in chosen)
def call(r,p):
 base=os.environ['MAKEFUN_ENV_URL'].rstrip('/')
 q=U.Request(base+r,data=json.dumps(p).encode(),headers={'Content-Type':'application/json'})
 with U.urlopen(q,timeout=30) as z:return json.loads(z.read().decode())
def run():
 while True:
  g=call('/game',{})
  if g.get('status')=='done':return
  while g.get('status')=='your_move':
   g=call('/move',{'game':g['game'],'move':pick(g['position'],g['legal_moves'])})
if __name__=='__main__':run()
