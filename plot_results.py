from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).parent; P=pd.read_csv(R/'runs.csv'); O=R.parent
blue='#365f8b'; orange='#c7652d'
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'figure.dpi':180})
custom=P[P.group=='custom']; x=np.arange(5)
fig,ax=plt.subplots(figsize=(7,2.5));ax.bar(x-.19,custom.dijkstra_explored,.38,label='Dijkstra',color=blue);ax.bar(x+.19,custom.astar_explored,.38,label='A*',color=orange);ax.set_xticks(x,[f'Dataset {i}' for i in range(1,6)]);ax.set_ylabel('Cells explored');ax.legend(frameon=False,ncol=2,loc='upper left');fig.tight_layout();fig.savefig(R/'custom.png',bbox_inches='tight');plt.close(fig)
fig,axs=plt.subplots(2,2,figsize=(7.5,5.7))
for ax,group,metric,title in [(axs[0,0],'size','explored','(a) 20% walls: cells explored'),(axs[0,1],'size_open','explored','(b) Open grids: cells explored'),(axs[1,0],'size','ms','(c) 20% walls: search time'),(axs[1,1],'size_open','ms','(d) Open grids: search time')]:
    a=P[P.group==group].groupby('setting'); xx=np.array(list(a.groups))**2
    for tag,color,label in [('dijkstra',blue,'Dijkstra'),('astar',orange,'A*')]:
        y=a[tag+'_'+metric].mean(); sd=a[tag+'_'+metric].std().fillna(0); slope=np.polyfit(np.log(xx),np.log(y),1)[0]
        ax.errorbar(xx,y,yerr=np.vstack([np.minimum(sd,y*.95),sd]),marker='o',ms=3,color=color,label=f'{label} ({slope:.2f})',lw=1.3,capsize=2)
    ax.set(xscale='log',yscale='log',xlabel='Grid cells (N²)',ylabel='Cells explored' if metric=='explored' else 'Time (ms)',title=title);ax.legend(frameon=False,fontsize=7.5)
fig.tight_layout(pad=1.2);fig.savefig(R/'scaling.png',bbox_inches='tight');plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(7.5,2.8))
for ax,group,xlabel in [(axs[0],'density','Target wall density'),(axs[1],'distance','Manhattan distance (steps)')]:
    a=P[P.group==group].groupby('setting');
    for tag,color,label in [('dijkstra',blue,'Dijkstra'),('astar',orange,'A*')]:
        y=a[tag+'_explored'].mean();sd=a[tag+'_explored'].std();ax.errorbar(y.index,y,yerr=sd,marker='o',ms=3,lw=1.3,capsize=2,color=color,label=label)
    ax.set(xlabel=xlabel,ylabel='Cells explored',title='(a) Wall density' if group=='density' else '(b) Start-to-goal distance');ax.legend(frameon=False,fontsize=8)
fig.tight_layout();fig.savefig(R/'sweeps.png',bbox_inches='tight');plt.close(fig)

