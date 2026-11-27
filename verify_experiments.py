"""AI-assisted independent review harness. Run alongside A*_grid.py and dataset*.txt.
Produces runs.csv; timings will vary. Requires Python standard library only."""
import csv, gc, heapq, platform, random, statistics, subprocess, sys, time, re
from collections import deque
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=(ROOT/'A*_grid.py').read_text()
# Wrap the exact submitted search loop (no input/output); change only heuristic for Dijkstra.
core=SOURCE[SOURCE.index('def heuristic'):SOURCE.index('if best[gr][gc] == INF:')]
functions={}
for name,code in [('astar',core),('dijkstra',core.replace('return abs(r - gr) + abs(c - gc)','return 0'))]:
    body='def search(grid,s,g):\n    rows,cols=len(grid),len(grid[0])\n    sr,sc=s; gr,gc=g\n'+''.join('    '+line+'\n' for line in code.splitlines())+'    return (None if best[gr][gc]==INF else best[gr][gc]),explored,parent\n'
    ns={'heapq':heapq}; exec(body,ns); functions[name]=ns['search']
MOVES=((-1,0),(1,0),(0,-1),(0,1))
def bfs(grid,s,g):
    q=deque([(s,0)]); seen={s}
    while q:
        (r,c),d=q.popleft()
        if (r,c)==g:return d
        for dr,dc in MOVES:
            a,b=r+dr,c+dc;n=(a,b)
            if 0<=a<len(grid) and 0<=b<len(grid[0]) and grid[a][b]==0 and n not in seen:
                seen.add(n);q.append((n,d+1))
    return None
def check_path(grid,s,g,cost,parent):
    if cost is None:return
    path=[g]
    while path[-1]!=s:
        path.append(parent[path[-1]]);assert len(path)<=cost+1
    assert len(path)==cost+1
    assert all(0<=r<len(grid) and 0<=c<len(grid[0]) and grid[r][c]==0 for r,c in path)
    assert all(abs(r-a)+abs(c-b)==1 for (r,c),(a,b) in zip(path,path[1:]))
def main():
    rng=random.Random(3358); records=[]
    def record(group,setting,index,grid,s,g,oracle,attempts=1):
        r,c=len(grid),len(grid[0]);dist=abs(s[0]-g[0])+abs(s[1]-g[1])
        rec=dict(group=group,setting=setting,index=index,rows=r,cols=c,wall_density=sum(map(sum,grid))/(r*c),distance=dist,shortest_steps=oracle,detour_ratio=oracle/dist if oracle is not None and dist else None,attempts=attempts)
        for name,fn in functions.items():
            times=[]
            for _ in range(3):
                gc.disable()
                try:
                    t=time.perf_counter_ns(); result=fn(grid,s,g); times.append((time.perf_counter_ns()-t)/1e6)
                finally:gc.enable()
            cost,count,parent=result;assert cost==oracle,(group,setting,index,name,cost,oracle)
            check_path(grid,s,g,cost,parent)
            rec[name+'_explored']=count;rec[name+'_ms']=statistics.median(times)
        records.append(rec)
    for i in range(1,6):
        lines=(ROOT/f'dataset{i}.txt').read_text().splitlines(); r,c=map(int,lines[1].split());s=tuple(map(int,lines[2].split()));g=tuple(map(int,lines[3].split()));grid=[list(map(int,l.split())) for l in lines[4:4+r]]
        expected=None if 'No path' in lines[-1] else int(lines[-1].split()[-1]);oracle=bfs(grid,s,g);assert oracle==expected
        record('custom',i,1,grid,s,g,oracle)
        raw='\n'.join(lines[1:4+r])+'\n'
        for name,src in [('astar',SOURCE),('dijkstra',SOURCE.replace('return abs(r - gr) + abs(c - gc)','return 0'))]:
            out=subprocess.run([sys.executable,'-c',src],input=raw,text=True,capture_output=True,check=True).stdout
            assert int(re.search(r'Cells explored: (\d+)',out).group(1))==records[-1][name+'_explored']
            m=re.search(r'Shortest steps: (\d+)',out);assert (int(m.group(1)) if m else None)==expected
            if expected is not None:
                p=[tuple(map(int,x)) for x in re.findall(r'\((\d+),(\d+)\)',re.search(r'^Path: (.*)$',out,re.M).group(1))]
                assert p[0]==s and p[-1]==g and len(p)==expected+1
                assert all(grid[a][b]==0 for a,b in p) and all(abs(a-c)+abs(b-d)==1 for (a,b),(c,d) in zip(p,p[1:]))
            else:assert 'No path' in out
    def generate(group,n,p,g,setting,reps):
        for i in range(reps):
            attempts=0
            while True:
                attempts+=1;grid=[[int(rng.random()<p) for _ in range(n)] for _ in range(n)] if p else [[0]*n for _ in range(n)]
                grid[0][0]=grid[g[0]][g[1]]=0;oracle=bfs(grid,(0,0),g)
                if oracle is not None:break
            record(group,setting,i+1,grid,(0,0),g,oracle,attempts)
    sizes=[10,20,40,80,160,320,640]
    for n in sizes:generate('size',n,.2,(n-1,n-1),n,3)
    for n in sizes:generate('size_open',n,0,(n-1,n-1),n,1)
    for p in [0,.05,.10,.15,.20,.25,.30]:generate('density',200,p,(199,199),p,5)
    for k in [10,25,50,75,100,150,199]:generate('distance',200,.2,(k,k),2*k,5)
    with (ROOT/'runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
    print(f'{len(records)} maps, {2*len(records)} algorithm/map checks passed; Python {platform.python_version()} on {platform.platform()}')
if __name__=='__main__':main()
