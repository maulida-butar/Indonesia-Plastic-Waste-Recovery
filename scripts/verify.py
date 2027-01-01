"""Recalculate primary and ancillary outcomes using the published input order.
Run after reproduce_primary_results.py. All outputs are conditional on the inputs.
"""
from pathlib import Path
import csv
import numpy as np

if not __debug__:
    raise RuntimeError('Use the default Python interpreter with assertions enabled.')
root=Path(__file__).resolve().parents[1]
data=root/'data'
results=root/'results'
def read(name, folder=data):
    with (folder/name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
def export(name,head,rows):
    with (results/name).open('w',newline='',encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(head)
        w.writerows(rows)
base=read('polymer_baseline.csv')
params=read('scenario_parameters.csv')
pol=['PET','HDPE','PP']
assert [r['polymer'] for r in base]==pol
assert [(r['scenario'].split()[0],r['polymer']) for r in params]==[(f'S{i}',p) for i in range(6) for p in pol]
W,F,I=np.array([[int(r[k]) for k in ('waste_tonnes_per_year','post_consumer_input_tonnes_per_year','industrial_input_tonnes_per_year')] for r in base]).T
A=np.array([[float(r[k]) for k in ['lower','mode','upper']] for r in params]).reshape(6,3,3)
assert np.all(np.diff(A,axis=2)>0) and A.min()>=0 and A.max()<=1
assert np.all(W>=F+I)
def samples(a,shared=False):
    rng=np.random.Generator(np.random.PCG64(42))
    u=rng.random((1 if shared else 6,10000,3))
    lo,mode,hi=[x[:,None,:] for x in a.transpose(2,0,1)]
    return np.where(u<(mode-lo)/(hi-lo),lo+np.sqrt(u*(mode-lo)*(hi-lo)),
                    hi-np.sqrt((1-u)*(hi-lo)*(hi-mode)))
R=samples(A)
M=R*W
T=M.sum(axis=2)
Y=T.mean(axis=1)
G=W.sum()-T
E=A.mean(axis=2)@W
gain=M.mean(axis=1)-M[0].mean(axis=0)
rows=[]
for i,r in enumerate(read("primary_simulation_summary.csv", results)):
    values=[Y[i],*np.quantile(T[i],[.05,.95]),G[i].mean(),*np.quantile(G[i],[.05,.95]),
            Y[i]/W.sum()*100,(Y[i]-Y[0])/(W.sum()-Y[0])*100,*gain[i]]
    np.testing.assert_allclose(values,list(map(float,list(r.values())[1:])),rtol=0,atol=1e-7)
    rows.append([f'S{i}',E[i],Y[i],Y[i]-E[i]])
assert len(rows)==6
export("analytic_checks.csv",["scenario","analytic","simulated","difference"],rows)
def shares(a,w):
    x=(samples(a)*w).sum(axis=2).mean(axis=1)/w.sum()
    return [100*x[0],100*x[5],100*(x[5]-x[0])/(1-x[0])]
exact=A.copy()
exact[0,:,1]=F/W
wide=A.copy()
wide[0,:,0]=[.45,.13,.08]
wide[0,:,2]=[.62,.30,.25]
alt=np.rint(5543019*np.array([.11,.22,.41])).astype(int)
s2=[shares(A,W),shares(A,alt),shares(exact,W),shares(wide,W)]
print('S2',np.round(s2,2),'weights',alt)
export('S2.csv',['specification','S0_percent','S5_percent','gap_reduction_percent'],[[name,*v] for name,v in zip(['primary','alternative weights','exact modes','wider bounds'],s2)])
corr=[[np.corrcoef(R[i,:,j],G[i])[0,1] for j in range(3)] for i in range(6)]
print('S5',np.round(corr,3))
export('S5.csv',['scenario',*pol],[[f'S{i}',*row] for i,row in enumerate(corr)])
def wins(t):
    pairs=np.diff(t[[5,3,1,4,2,0]],axis=0)<0
    return np.r_[pairs.mean(axis=1),pairs.all(axis=0).mean()]*100
s6=np.array([wins(T),wins((samples(A,True)*W).sum(axis=2))]).T
print('S6',s6)
export('S6.csv',['comparison','independent_percent','common_percentiles_percent'],[[k,*v] for k,v in zip(['S5>S3','S3>S1','S1>S4','S4>S2','S2>S0','full'],s6)])
ceiling=F[0]+434745-306724
restricted=np.minimum(M[2,:,0],ceiling).mean()+F[1:].sum()
half=(T[0]+T[5])/2
metrics=dict(bottle_ceiling=ceiling,exceedances=(M[2,:,0]>ceiling).sum(),S2_PET=M[2,:,0].mean(),S5_PET=M[5,:,0].mean(),
    restricted_total=restricted,restricted_gain=restricted-F.sum(),unrestricted_gain=Y[2]-F.sum(),
    gain_p05=np.quantile(T[5]-T[0],.05),gain_p95=np.quantile(T[5]-T[0],.95),
    pp_gain_percent=100*gain[5,2]/(Y[5]-Y[0]),q_percent=100*(Y[3]-Y[0])/(Y[5]-Y[0]),
    half_win_percent=100*(half>T[3]).mean(),half_share=100*half.mean()/W.sum(),
    half_p05=100*np.quantile(half,.05)/W.sum(),half_p95=100*np.quantile(half,.95)/W.sum(),
    adjusted_reduction_pct=100*(Y[5]-Y[0])/(W.sum()-Y[0]-I.sum()))
print('Mean gain threshold (%):', round(metrics['q_percent'], 2))
export('diagnostics.csv',['metric','value'],metrics.items())
targets=[]
for x in [0,.25,.5,.75,1]:
    target=Y[3]-Y[0]-x*gain[5,:2].sum()
    targets.append([x*100,target,100*target/gain[5,2]])
export('Table4.csv',['PET_HDPE_percent','PP_required_tonnes','PP_gain_percent'],targets)
export('S1.csv',list(params[0]),[list(r.values()) for r in params])
national=5543019
post=1238457
industry=679512
export('S3.csv',['flow','tonnes_per_year'],zip(['waste','post_consumer','industrial','combined','post_consumer_gap','combined_gap','reported_unrecovered_approx'],[national,post,industry,post+industry,national-post,national-post-industry,3120000]))
export('Table2.csv',['polymer','waste','input','input_percent','gap'],[[k,w,f,f/w*100,w-f] for k,w,f in zip(pol+['Total'],[*W,W.sum()],[*F,F.sum()])])
np.testing.assert_array_equal(np.round(s2,2),[[24.18,49.95,33.99],[24.13,49.88,33.94],[24.24,49.95,33.94],[23.72,49.95,34.38]])
np.testing.assert_array_equal(np.round(corr,3),[[-.243,-.370,-.900],[-.242,-.355,-.900],[-.366,-.343,-.871],[-.228,-.372,-.902],[-.241,-.336,-.906],[-.238,-.364,-.898]])
np.testing.assert_array_equal(np.round(s6,2),np.column_stack(([100,91.75,88.44,83.5,93.13,59.95],[100]*6)))
assert round(metrics['q_percent'],2)==54.79 and metrics['exceedances']==5099
assert round(metrics['restricted_total'])==1042811
assert round(Y[5]-Y[0])==983548 and round(metrics['pp_gain_percent'],2)==58.14
assert np.round([v[1] for v in targets]).tolist()==[538878,435939,333000,230061,127123]
assert np.all(A[:,:,2]*W + I <= W), 'Upper rate leaves insufficient mass for fixed industrial receipts.'
assert round(metrics['adjusted_reduction_pct'],2)==39.66
assert round(metrics['half_win_percent'],2)==32.08
assert round(metrics['half_share'],2)==37.06
assert round(metrics['half_p05'],2)==34.70 and round(metrics['half_p95'],2)==39.46
assert int(ceiling)==450888 and round(metrics['restricted_gain'])==118220
assert round(metrics['unrestricted_gain'])==154818
assert round(metrics['S5_PET']-434745)==60489
assert np.rint(gain[5]).tolist()==[176372,235383,571793]
assert np.rint([metrics['gain_p05'], metrics['gain_p95']]).tolist()==[800680,1165661]
# All six reporting scenarios use the same conversion from receipts to shares.
shares_by_draw = T / W.sum() * 100
pct_rows = [[f'S{i}',v.mean(),*np.quantile(v,[.05,.95])] for i,v in enumerate(shares_by_draw)]
np.testing.assert_array_equal(np.round(np.array([row[1:] for row in pct_rows]),2),
    [[24.18,20.86,27.59],[34.26,30.83,37.56],[28.28,25.37,31.39],
     [38.30,34.94,41.76],[30.91,27.76,34.00],[49.95,46.60,53.38]])
export('Table3_shares.csv',['scenario','mean_percent','p05_percent','p95_percent'],pct_rows)
export('S2_bounds.csv',['specification','polymer','lower','mode','upper'],
       [[name,k,*a[0,j]] for name,a in [('primary',A),('exact modes',exact),('wider bounds',wide)] for j,k in enumerate(pol)])
print('All numerical regression checks passed for the supplied inputs.')
