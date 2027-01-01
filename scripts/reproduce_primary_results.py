from pathlib import Path
import csv
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MultipleLocator, PercentFormatter
from matplotlib.font_manager import findfont, FontProperties
root=Path(__file__).resolve().parents[1]
data=root/'data'
results=root/'results'
results.mkdir(exist_ok=True)
out=root/'figures'
out.mkdir(exist_ok=True)
with (data/'polymer_baseline.csv').open() as f:
    baseline=list(csv.DictReader(f))
W=np.array([int(r['waste_tonnes_per_year']) for r in baseline])
with (data/'scenario_parameters.csv').open() as f:
    param_rows=list(csv.DictReader(f))
params=np.array([[float(r[k]) for k in ('lower','mode','upper')] for r in param_rows]).reshape(6,3,3)
rng=np.random.default_rng(42)
M=np.array([rng.triangular(p[:,0],p[:,1],p[:,2],size=(10000,3))*W for p in params])
F=M.sum(axis=2); gaps=W.sum()-F; mean=F.mean(axis=1)
order=[0,2,4,1,3,5]
names=['S0 Business as usual','S1 Producer funding','S2 Deposit-led','S3 Separation + MRF','S4 Redesign','S5 Integrated']
colors=['#88B7D6','#E2AC75','#80C0AF']
font='Times New Roman'
try: findfont(FontProperties(family=font),fallback_to_default=False)
except ValueError: font='Liberation Serif'
mpl.rcParams.update({'font.family':font,'font.size':10,'font.weight':'normal','text.color':'black',
    'axes.labelcolor':'black','axes.edgecolor':'black','axes.linewidth':.75,'axes.labelsize':10,
    'xtick.color':'black','ytick.color':'black','xtick.labelsize':9,'ytick.labelsize':9,
    'legend.fontsize':9,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False,
    'xtick.major.width':.75,'ytick.major.width':.75, 'savefig.dpi':600})
def save(fig,num):
    fig.savefig(out/f'Figure_{num}.tiff',dpi=600,pil_kwargs={'compression':'tiff_lzw'},facecolor='white')
    fig.savefig(out/f'Figure_{num}.png',dpi=600,facecolor='white')
    plt.close(fig)
def haxis(ax):
    ax.grid(axis='x',color='#d7d7d7',linewidth=.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y',length=0)
# format shares
# Source: SWI (2025), Table 10, p. 49. The format classes overlap.
with (data/'format_inputs.csv').open(encoding='utf-8-sig', newline='') as f:
    formats=list(csv.DictReader(f))
labs=[v['format'] for v in formats]
vals=np.array([round(100*int(v['post_consumer_input_tonnes_per_year'])/
                     int(v['waste_tonnes_per_year']),2) for v in formats])
np.testing.assert_array_equal(vals,[70.55,59.54,11.46,28.19,5.27,19.19,.16])
fig,ax=plt.subplots(figsize=(6.2,3.25))
fig.subplots_adjust(left=.29,right=.95,bottom=.19,top=.96)
yy=np.arange(len(vals))
for y,v,col in zip(yy,vals,[colors[0],colors[1],colors[1],colors[2],colors[2],'#a6afb5','#a6afb5']):
    ax.hlines(y,0,v,color=col,linewidth=2.4);ax.scatter(v,y,s=30,color=col,edgecolor='black',linewidth=.4,zorder=3)
    ax.text(v+1.5,y,f'{v:.2f}%',va='center',fontsize=9)
ax.set_yticks(yy,labs);ax.invert_yaxis();ax.set_xlim(0,82);ax.set_ylim(6.5,-.5);ax.set_xticks([0,20,40,60,80]);ax.set_xlabel('Post-consumer input as a share of waste generated (%)');haxis(ax)
save(fig,1)
# intervals
fig,ax=plt.subplots(figsize=(6.2,3.1));fig.subplots_adjust(left=.32,right=.955,bottom=.19,top=.96)
for y,i in enumerate(order):
    m=gaps[i].mean()/1e6; lo,hi=np.quantile(gaps[i],[.05,.95])/1e6
    c='#A55B24' if i==0 else '#00786e' if i==5 else '#32678c'
    ax.errorbar(m,y,xerr=[[m-lo],[hi-m]],fmt='o',color=c,markersize=5,capsize=3,elinewidth=1.6,capthick=1)
    ax.text(hi+.04,y,f'{m:.3f}',va='center',fontsize=9)
ax.set_yticks(np.arange(6),[names[i] for i in order]);ax.invert_yaxis();ax.set_xlim(1.65,3.25);ax.set_xticks(np.arange(1.75,3.26,.25));ax.set_xlabel('Annual input gap (million tonnes)');haxis(ax)
save(fig,2)
# contributions
fig,ax=plt.subplots(figsize=(6.2,3.25));fig.subplots_adjust(left=.32,right=.96,bottom=.2,top=.84)
gain=(M.mean(axis=1)-M[0].mean(axis=0))/1000
ordg=order[1:]; left=np.zeros(5)
for i,p in enumerate(['PET','HDPE','PP']):
    vals=gain[ordg,i]
    ax.barh(np.arange(5),vals,left=left,color=colors[i],height=.55,label=p,edgecolor='white',linewidth=.5)
    for j,(l,v) in enumerate(zip(left,vals)):
        if v>=100: ax.text(l+v/2,j,f'{v:.0f}',ha='center',va='center',fontsize=9)
    left+=vals
for j,t in enumerate(left):ax.text(t+13,j,f'{t:.1f}',va='center',fontsize=9)
ax.set_yticks(np.arange(5),[names[i] for i in ordg]);ax.invert_yaxis();ax.set_xlim(0,1110);ax.set_xticks([0,200,400,600,800,1000]);ax.set_xlabel('Additional annual input relative to S0 (thousand tonnes)');haxis(ax)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.015),ncol=3,frameon=False)
save(fig,3)
# break-even
q=np.linspace(0,1,101); R=(F[0,None,:]+q[:,None]*(F[5,None,:]-F[0,None,:]))/W.sum()*100
m=R.mean(axis=1); low,high=np.quantile(R,[.05,.95],axis=1)
s3=mean[3]/W.sum()*100; qb=(mean[3]-mean[0])/(mean[5]-mean[0])
fig,ax=plt.subplots(figsize=(6.2,3.45));fig.subplots_adjust(left=.12,right=.95,bottom=.18,top=.93)
ax.fill_between(q*100,low,high,color='#B8DDD6',alpha=.65,label='S5 partial implementation: 90% interval')
ax.plot(q*100,m,color='#00786e',linewidth=1.8,label='S5 partial implementation: mean')
ax.axhline(s3,color='#32678c',linestyle='--',linewidth=1.2,label=f'S3 mean ({s3:.2f}%)')
ax.plot([qb*100,qb*100],[18,s3],color='#A55B24',linestyle=':',linewidth=1.2);ax.scatter(qb*100,s3,color='#A55B24',s=22,zorder=4)
ax.scatter([0,50,100],[m[0],m[50],m[-1]],s=18,color='#00786e',zorder=4)
ax.annotate(f'50%: {m[50]:.2f}%',(50,m[50]),xytext=(22,29.5),fontsize=9,arrowprops={'arrowstyle':'-','lw':.65})
ax.annotate(f'Break-even: {qb*100:.2f}%',(qb*100,s3),xytext=(63,33),fontsize=9,arrowprops={'arrowstyle':'-','lw':.65})
ax.text(1,m[0]-2.1,f'{m[0]:.2f}%',fontsize=9); ax.text(99,m[-1]+.7,f'{m[-1]:.2f}%',fontsize=9,ha='right')
ax.set_xlim(0,100);ax.set_ylim(18,56);ax.set_xticks([0,25,50,75,100]);ax.set_yticks([20,30,40,50]);ax.set_xlabel('Proportion of assumed S5 incremental gain achieved (%)');ax.set_ylabel('Post-consumer input share (%)');ax.grid(axis='y',color='#ddd',linewidth=.5)
ax.legend(loc='upper left',frameon=False,fontsize=9)
save(fig,4)
# physical ceiling
fig,ax=plt.subplots(figsize=(6.2,2.9));fig.subplots_adjust(left=.33,right=.96,bottom=.21,top=.93)
y=np.arange(4); reported=int(baseline[0]['post_consumer_input_tonnes_per_year'])
val=np.array([reported,reported+int(formats[0]['waste_tonnes_per_year'])-int(formats[0]['post_consumer_input_tonnes_per_year']),M[2,:,0].mean(),M[5,:,0].mean()])/1000
labs=['Reported PET input','Bottle-only ceiling','S2 mean PET input','S5 mean PET input']
ax.axvline(val[1],color='#A55B24',ls='--',lw=1.0,zorder=2)
ax.hlines(y,0,val,color=['#32678c','#A55B24','#32678c','#00786e'],linewidth=2)
ax.scatter(val,y,s=30,color=['#32678c','#A55B24','#32678c','#00786e'],zorder=3)
for yi,vi in zip(y,val):ax.text(vi+8,yi,f'{vi:.3f}',va='center',fontsize=9)
ax.set_yticks(y,labs);ax.invert_yaxis();ax.set_xlim(0,565);ax.set_xticks([0,100,200,300,400,500]);ax.set_xlabel('Annual PET input (thousand tonnes)');haxis(ax)
save(fig,5)
print('Font:',font,'means:',mean,'break-even:',qb,'midpoint:',m[50],np.quantile(R[50],[.05,.95]))

# Export primary scenario means and central simulation intervals.
with (results/'primary_simulation_summary.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['scenario','mean_input_tonnes','input_p05_tonnes','input_p95_tonnes','mean_gap_tonnes','gap_p05_tonnes','gap_p95_tonnes','mean_input_share_percent','mean_gap_reduction_percent','PET_gain_tonnes','HDPE_gain_tonnes','PP_gain_tonnes'])
    for i in range(6):
        writer.writerow([names[i],mean[i],*np.quantile(F[i],[.05,.95]),gaps[i].mean(),*np.quantile(gaps[i],[.05,.95]),mean[i]/W.sum()*100,(gaps[0].mean()-gaps[i].mean())/gaps[0].mean()*100,*((M[i].mean(axis=0)-M[0].mean(axis=0)))])
print('S5 partial 50% wins against S3:',np.mean(R[50] > F[3]/W.sum()*100))
