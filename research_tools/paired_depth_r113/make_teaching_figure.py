"""Draw the verified R112 synthetic example, not environmental observations."""
from paired_depth import Family
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path
import sys
A=list('ABCDE');B=list('CAEBD');f=Family(A,B,{'A'},set('BCD'),1,2)
p=f.states(); assert set(p)=={(2,4),(3,2),(4,5)} and (2,2) not in p
assert f.witness((2,4),p[2,4])==frozenset('AB')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'axes.linewidth':.9})
fig,ax=plt.subplots(figsize=(7.5,4.65));fig.subplots_adjust(left=.025,right=.975,top=.965,bottom=.04);ax.set(xlim=(0,10),ylim=(0,7.9));ax.axis('off')
for z,(title,pair,expect) in enumerate([('Feasible candidate (2, 4)',(2,4),True),('Infeasible candidate (2, 2)',(2,2),False)]):
    top=7.65-z*3.97; a,b=pair; F={A[a-1],B[b-1]}&set('BCD');fixed={'A'}|F; s=1-len(F); u=1-len(fixed&set(A[:a-1]));v=1-len(fixed&set(B[:b-1]));cats={ij:[] for ij in ('00','01','10','11')}
    for x in sorted(set('BCD')-F):cats[f'{int(x in A[:a-1])}{int(x in B[:b-1])}'].append(x)
    assert (pair in p)==expect
    ax.text(.05,top,title,fontsize=12,fontweight='bold',color='#19343c',va='top')
    for j,(o,d) in enumerate([(A,a),(B,b)]):
        y=top-.88-j*.68;ax.text(.12,y+.23,f'Order {j}',va='center')
        for i,item in enumerate(o,1):
            x=1.25+(i-1)*.72;end=i==d;prefix=i<d
            face='#e7f2ee' if prefix else 'white';edge='#167363' if end else '#a6b5bc';ax.add_patch(Rectangle((x,y),.59,.48,facecolor=face,edgecolor=edge,lw=2 if end else .8))
            ax.text(x+.295,y+.24,item,ha='center',va='center',fontweight='bold' if end else 'normal')
            ax.text(x+.295,y-.07,str(i),ha='center',va='top',fontsize=7.5,color='#51636d')
    ax.text(5.35,top-.70,'Forced tied IDs: '+(', '.join(sorted(F)) or 'none'),va='top',fontsize=10)
    ax.text(5.35,top-1.13,rf'$s={s},\ u={u},\ v={v}$',fontsize=11,va='top')
    ax.text(5.35,top-1.63,'Remaining tie categories',fontsize=9.5,fontweight='bold',va='top')
    for i,(k,vals) in enumerate(cats.items()):
        x=5.35+(i%2)*2.1;y=top-2.38-(i//2)*.48
        ax.text(x,y,rf'$N_{{{k}}}={len(vals)}$ : '+(', '.join(vals) or '–'),fontsize=10,va='center')
    ax.text(.12,top-2.40,'Shading: strict prefix. Outline: endpoint.',fontsize=9,color='#405861')
    ax.text(.12,top-2.91,('Witness {A, B}; one target in each prefix.' if expect else 'No free slot for C in the second prefix.'),fontsize=9.6,color='#14665b' if expect else '#8c4935',fontweight='bold')
    if z==0:ax.plot([.05,9.95],[top-3.5]*2,color='#c4cdd0',lw=.8)
fig.savefig(sys.argv[1] if len(sys.argv)>1 else 'Fig07_paired_depth_example.pdf');plt.close(fig)
