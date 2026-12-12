#!/usr/bin/env python3
"""Editorial re-rendering from frozen aggregate outputs; no model fit.
Run from the source folder: python regenerate_review_figures.py.
Three results plots are regenerated. The workflow, map, external decision figure
and two supplementary figures remain frozen. Inputs: figure_inputs/PROVENANCE.json.
"""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
ROOT=Path(__file__).resolve().parent
IN=ROOT/'figure_inputs'; OUT=ROOT/'figures'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':10,'axes.titleweight':'bold','xtick.labelsize':8.2,'ytick.labelsize':8.6,'legend.fontsize':8.3,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#24343d','axes.linewidth':1.05,'axes.labelweight':'semibold','xtick.major.width':1.0,'ytick.major.width':1.0,'text.color':'#172c3a','axes.labelcolor':'#172c3a','xtick.color':'#202d35','ytick.color':'#202d35','savefig.facecolor':'white','hatch.linewidth':0.55})
BLUE='#236c91'; ORANGE='#bd7337'; INK='#19394c'; TEAL='#007e84'; GRAY='#d4dfe5'; PALE='#edf3f6'
META={'CreationDate':None,'ModDate':None,'Creator':'Deterministic aggregate figure rendering'}
def read(name):
 with open(IN/name,newline='') as f:return list(csv.DictReader(f))
def save(fig,name):
 # Keep the already approved workflow PDF unchanged.
 if name == 'Fig02_integrated_workflow.pdf':
  plt.close(fig);return
 # Presentation only: keep axis limits, tick positions, data and figure geometry.
 if name != 'Fig02_integrated_workflow.pdf':
  for axis in fig.axes:
   for t in axis.get_xticklabels()+axis.get_yticklabels(): t.set_fontweight('semibold')
   for spine in ('left','bottom'):
    axis.spines[spine].set_visible(True);axis.spines[spine].set_color('#24343d');axis.spines[spine].set_linewidth(1.05)
   axis.tick_params(axis='both',color='#24343d',labelcolor='#202d35',width=1.0)
 fig.savefig(OUT/name,metadata=META);plt.close(fig)
# Figure 2: merge lab design and nested assessment. A compact record-to-decision
# diagram replaces the duplicated matrix (complete model requirements stay in Table 2).
fig=plt.figure(figsize=(6.30,4.75));a=fig.add_axes([0,0,1,1]);a.set_xlim(0,454);a.set_ylim(0,342);a.axis('off')
def txt(x,y,s,size=9,weight='normal',color=INK,ha='left',va='center'):
 a.text(x,y,s,fontsize=size,fontweight=weight,color=color,ha=ha,va=va,linespacing=1.25)
def box(x,y,w,h,face,edge=GRAY):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.35,rounding_size=4',facecolor=face,edgecolor=edge,linewidth=.85))
def arrow(x1,y1,x2,y2,color='#607983'):
 a.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=9,linewidth=1.0,color=color))
txt(8,330,'a  Historical preparation and matched chemical targets',11,'bold')
for x,c,title,lines in [(8,TEAL,'Amman–Airport · 2021 · 43 records',['Fine <125 µm | coarse 125–250 µm','LF and HF on each magnetic fraction','One chemical reference per specimen:','Fine-portion digestion → FAAS']),(231,ORANGE,'Al-Karak · 2009 · 114 records',['Fine <63 µm | coarse 63–150 µm','LF and HF on each magnetic fraction','One chemical reference per site:','Upper-coarse acid extraction → ICP-MS'])]:
 box(x,226,215,91,'#f4f7f8',c);txt(x+7,305,title,9.1,'bold',c)
 for j,l in enumerate(lines):txt(x+7,288-j*14,l,8.35,weight='bold' if j==3 else 'normal')
txt(227,215,'Recorded magnetics + one operational chemical reference per metal',8.5,ha='center');arrow(227,207,227,196)
txt(8,190,'b  Nested evaluation: test chemistry withheld until ranking is frozen',10.2,'bold')
# Four stages stacked in a two-by-two reading path. Direct arrows enforce order.
boxes=[(8,126,215,48,'1  Hold out whole group(s)','Outer groups; test magnetics available.'),(231,126,215,48,'2  Select within training','Inner folds: REC or MAE; model menu.'),(231,58,215,48,'3  Freeze and rank','Refit on outer training; select assay list.'),(8,58,215,48,'4  Reveal held-out chemistry','Score recall and retrospective workload.')]
for i,(x,y,w,h,t,s) in enumerate(boxes):
 color=ORANGE if i==3 else BLUE;box(x,y,w,h,'#fff5eb' if i==3 else '#eff5f8',color);txt(x+9,y+32,t,9.5,'bold',color);txt(x+9,y+15,s,8.5)
arrow(223,150,231,150);arrow(338,126,338,106);arrow(231,82,223,82,ORANGE)
txt(227,117,'TRAIN / RANK',7.5,'bold',BLUE,ha='center');
txt(227,48,'TEST CHEMISTRY USED ONLY AFTER STEP 3',8,'bold',ORANGE,ha='center')
box(8,8,438,27,'#f4f7f8');txt(227,25,'Same held-out batch, chemical targets and assay quota for every policy.',8.6,'bold',ha='center');txt(227,14,'Historical simulation only; no new assays or prospective validation.',8.1,ha='center')
save(fig,'Fig02_integrated_workflow.pdf')
# Figure 3: two linked endpoints, common scale and explicit numerator/denominator.
rows=read('individual_display.csv');fig,axs=plt.subplots(2,2,figsize=(6.30,5.15),gridspec_kw={'height_ratios':[8,4],'width_ratios':[1.04,1]});fig.subplots_adjust(left=.095,right=.97,bottom=.092,top=.865,hspace=.42,wspace=.17)
for i,c in enumerate(['Amman','Al-Karak']):
 rs=[r for r in rows if r['campaign']==c]; n=len(rs); y=np.arange(n); den=int(rs[0]['cases']); ax,bx=axs[i];
 ax.axvline(0,color='#71838e',lw=.8);ax.grid(axis='x',color='#e2e8eb',lw=.65);ax.set_axisbelow(True)
 ds=[[100*(float(r['M10'])-float(r['M00'])) for r in rs],[100*(float(r['Mplus'])-float(r['M10'])) for r in rs]]
 cnt=[[int(r['freq_pass']) for r in rs],[int(r['expanded_pass']) for r in rs]]
 for j,(col,hat,off) in enumerate([(BLUE,None,-.21),(ORANGE,'///',.21)]):
  ax.barh(y+off,ds[j],height=.36,color=col,hatch=hat,edgecolor=col if not hat else '#8e521f',linewidth=.45)
  vals=np.array(cnt[j])*100/den
  bx.barh(y+off,vals,height=.36,color=col,hatch=hat,edgecolor=col if not hat else '#8e521f',linewidth=.45)
  for yy,v,nn in zip(y+off,vals,cnt[j]): bx.text(v+1.4,yy,f'{nn}/{den}',fontsize=7.1,va='center',ha='left')
 for p in (ax,bx):p.set_ylim(n-.42,-.65);p.spines['left'].set_visible(False);p.tick_params(axis='y',length=0)
 ax.set_yticks(y,[r['metal'] for r in rs]);bx.set_yticks(y,[]);ax.set_xlim(-12,25);ax.set_xticks([-10,0,10,20]);bx.set_xlim(0,124);bx.set_xticks([0,25,50,75,100]);bx.grid(axis='x',color='#e2e8eb',lw=.65);bx.set_axisbelow(True)
 ax.set_title(f'{"a" if i==0 else "c"}  {c}: recall change',loc='left');bx.set_title(f'{"b" if i==0 else "d"}  Strict pass counts',loc='left');ax.set_xlabel('Mean recall change (pp)');bx.set_xlabel('Cases passing (%)')
fig.legend(handles=[Rectangle((0,0),1,1,facecolor=BLUE,label=r'Frequency: $M_{00}\to M_{10}$'),Rectangle((0,0),1,1,facecolor=ORANGE,edgecolor='#8e521f',hatch='///',label=r'Expanded: $M_{10}\to M_+$')],loc='upper center',bbox_to_anchor=(.5,.965),frameon=False,ncol=2,columnspacing=1.3)
save(fig,'Fig03_decision_and_robustness.pdf')
# Figure 4: central recall via dots rather than truncated bars, all original
# menus retained. Explicit denominators for the two selection objectives.
rows=[r for r in read('rank_reselect_central.csv') if r['convention']=='integer']; q=[r for r in read('rank_reselect_summary.csv') if r['convention']=='integer' and r['scope']=='quarter'];
pol=['M00','M10','M01','M11','Mplus','DF','DC','DI']; labs=[r'$M_{00}$',r'$M_{10}$',r'$M_{01}$',r'$M_{11}$',r'$M_+$','DF','DC','DI']; vals={(r['objective'],r['policy']):100*float(r['macro_recall']) for r in rows};counts={(r['objective'],r['comparison']):int(r['equal']) for r in q};assert len(vals)==16 and len(counts)==4 and all(int(r['cases'])==80 for r in q)
fig, (ax,bx)=plt.subplots(1,2,figsize=(6.30,3.55),gridspec_kw={'width_ratios':[1.14,1]});fig.subplots_adjust(left=.10,right=.96,bottom=.14,top=.78,wspace=.37)
y=np.arange(8);ax.axhspan(4.5,7.5,color='#f0f3f5',zorder=0);ax.axhline(4.5,color='#b1c1cb',lw=.75)
for j,(obj,col,mk,off) in enumerate([('REC',BLUE,'o',-.13),('MAE',ORANGE,'s',.13)]):
 ax.scatter([vals[obj,p] for p in pol],y+off,color=col,marker=mk,s=27,zorder=3,label=obj,edgecolor='white',linewidth=.35)
for i,p in enumerate(pol):ax.plot([vals['REC',p],vals['MAE',p]],[i-.13,i+.13],color='#667d8b',lw=1.4,zorder=1)
ax.set_yticks(y,labs);ax.set_ylim(7.55,-.55);ax.set_xlim(43,54);ax.set_xticks([44,46,48,50,52,54]);ax.grid(axis='x',color='#e2e8eb');ax.set_axisbelow(True);ax.set_xlabel('Mean macro recall (%)');ax.set_title('a  Central common-list recall',loc='left');ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
y2=[0,1,2.6,3.6]; bx.axhline(1.8,color='#d4dfe5',lw=.8)
for yv,(comparison,obj) in zip(y2,[('frequency','REC'),('frequency','MAE'),('expanded','REC'),('expanded','MAE')]):
 val=counts[obj,comparison]; col=BLUE if obj=='REC' else ORANGE; bx.barh(yv,val,height=.58,color=col,hatch=None if obj=='REC' else '///',edgecolor=col if obj=='REC' else '#8e521f',linewidth=.45);bx.text(val+2,yv,f'{val}/80',fontsize=8,va='center')
bx.set_yticks(y2,['Freq. REC','Freq. MAE','Exp. REC','Exp. MAE'],fontsize=8);bx.set_ylim(4.1,-.55);bx.set_xlim(0,96);bx.set_xticks([0,20,40,60,80]);bx.set_xlabel('Cases passing (of 80)');bx.set_title('b  Deletion sensitivity',loc='left');bx.grid(axis='x',color='#e2e8eb');bx.set_axisbelow(True);bx.spines['left'].set_visible(False);bx.tick_params(axis='y',length=0,pad=2)
fig.legend(handles=[Line2D([0],[0],marker='o',color=BLUE,linestyle='None',label='Recovery-directed (REC)',markersize=6),Line2D([0],[0],marker='s',color=ORANGE,linestyle='None',label='Error-directed (MAE)',markersize=6)],loc='upper center',bbox_to_anchor=(.5,.94),ncol=2,frameon=False)
save(fig,'Fig05_common_list.pdf')
# Figure 5: every exact R94 workload cell, represented at its true coordinates.
# Coincident positions use proportional marker area; heatmap counts only strictly
# positive released-assay savings, not joint passes. All counts verified exactly.
rows=read('workload_summary.csv');assert len(rows)==576;coords=Counter((Fraction(r['worst_metal_delta']),int(r['saving'])) for r in rows);pos=sum(int(r['saving'])>0 for r in rows);gate=sum(int(r['gate']) for r in rows);assert(pos,gate)==(375,0) and sum(coords.values())==576
rec=['1/2','3/4','9/10'];releases=['1','2','4','8'];total=np.zeros((3,4),int);hits=np.zeros((3,4),int)
for r in rows:
 i,j=rec.index(r['recovery']),releases.index(r['release']);total[i,j]+=1;hits[i,j]+=int(int(r['saving'])>0)
assert np.all(total==48) and hits.sum()==375
fig=plt.figure(figsize=(6.30,5.1));gs=fig.add_gridspec(2,1,height_ratios=[2.2,1],left=.115,right=.965,top=.86,bottom=.105,hspace=.62);ax=fig.add_subplot(gs[0]);bx=fig.add_subplot(gs[1]);
# Shade only the strict positive-savings / nonnegative recall region.
ax.add_patch(Rectangle((0,0),3,21,facecolor='#e2f1ec',edgecolor='none',zorder=0));ax.axhline(0,color='#81939d',lw=.8);ax.axvline(0,color='#81939d',lw=.8);ax.grid(color='#e5eaed',lw=.6,zorder=0);ax.set_axisbelow(True)
for positive,col in [(True,BLUE),(False,ORANGE)]:
 points=[(float(x)*100,y,n) for (x,y),n in coords.items() if (y>0)==positive];ax.scatter([p[0] for p in points],[p[1] for p in points],s=[9*p[2] for p in points],facecolor=col,edgecolor='white',linewidth=.25,alpha=.82,zorder=2)
ax.set_xlim(-19,3);ax.set_ylim(-17,21);ax.set_xticks([-18,-15,-12,-9,-6,-3,0,3]);ax.set_yticks([-15,-10,-5,0,5,10,15,20]);ax.set_xlabel('Worst-metal mean recall change (pp)');ax.set_ylabel('Summed released-assay savings');ax.set_title('a  Joint decision test: all 576 recorded cells',loc='left');ax.text(1.45,19,'Joint\npass\nregion',ha='center',va='top',fontsize=8.1,color='#235e56',fontweight='bold')
fig.text(.5,.360,'Blue: positive saving (375)   |   Orange: zero or negative (201)   |   Marker area: coincident cells',ha='center',fontsize=7.1,color='#536b79')
cmap=LinearSegmentedColormap.from_list('display',['#f0f5f7','#8fb8ca','#236c91']);im=bx.imshow(hits,aspect='auto',vmin=0,vmax=48,cmap=cmap)
for i in range(3):
 for j in range(4):bx.text(j,i,f'{hits[i,j]}/48',ha='center',va='center',fontsize=9,fontweight='bold',color='white' if hits[i,j]>=33 else INK)
bx.set_xticks(range(4),releases);bx.set_yticks(range(3),['50%','75%','90%']);bx.set_xlabel('Result-release size (assays)');bx.set_ylabel('Recovery target');bx.set_title('b  Positive savings alone, by target and release size',loc='left');bx.tick_params(length=0);[sp.set_visible(False) for sp in bx.spines.values()]
fig.text(.5,.955,'Every one of the 48 setting-by-objective-by-menu contrasts loses recall for ≥1 metal.',ha='center',fontsize=8.15,color='#4c6575')
fig.text(.5,.012,'Repeated overlapping batches; retrospective assay opportunities, not measured savings.',ha='center',fontsize=7.6,color='#4c6575')
save(fig,'Fig05_local_joint_workload.pdf')
print('Three plots regenerated from frozen aggregate inputs; workflow retained. 12 individual rows; 16 central recall values; 4 pass counts; 576 exact workload cells; 375 positive savings, 0 passes.')
