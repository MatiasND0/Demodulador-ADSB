from pathlib import Path
import numpy as np,json
p=Path(__file__).resolve().parent
# Same BVD model, new design criterion: 14 MHz *absolute* -3 dB.
base=(p.parent/'sintetizar.py').read_text()
exec(base[:base.index('if __name__')])
f=np.unique(np.r_[np.arange(10,1020,25),np.arange(1020,1065.01,1),np.arange(1076,1104.01,.25),np.arange(1115,1170.01,1),np.arange(1170,3000,25),3000,1083,1097,1085,1095,1090])
pb1=(f>=1085)&(f<=1095);pb2=(f>=1083)&(f<=1097)
# Worst case at interfaces: choose the higher adjacent attenuation.
stop=np.zeros_like(f)
for lo,hi,lim in [(10,1020,40),(1020,1040,45),(1040,1060,40),(1060,1065,30),(1115,1120,30),(1120,1700,40),(1700,2000,37),(2000,3000,32)]:
    z=(f>=lo)&(f<=hi);stop[z]=np.maximum(stop[z],lim)
edge=np.searchsorted(f,[1083,1097]); center=np.searchsorted(f,1090)
outside=((f>=1076)&(f<1083))|((f>1097)&(f<=1104))
def cost(x,n):
    h,r=model(x,n,f);a=-db(h);rl=-db(r)
    c=20*np.mean((a[:,edge]-2.95)**2,axis=1)
    c+=4*np.mean((a[:,pb1]-1.6)**2,axis=1)+2*(a[:,center]-1.6)**2
    c+=15*np.mean(np.maximum(a[:,pb2]-3,0)**2,axis=1)
    c+=12*np.maximum(np.ptp(a[:,pb1],axis=1)-.6,0)**2
    c+=5*np.mean(np.maximum(3-a[:,outside],0)**2,axis=1)
    c+=.15*np.mean(np.maximum(17-rl[:,pb1],0)**2,axis=1)+.5*np.mean(np.maximum(12-rl[:,pb1],0)**2,axis=1)
    c+=.3*np.mean(np.maximum(10-rl[:,pb2],0)**2,axis=1)
    c+=2*np.mean(np.maximum(stop[stop>0]+1.5-a[:,stop>0],0)**2,axis=1)
    phase=np.unwrap(np.angle(h[:,pb1]),axis=1);gd=-np.gradient(phase,2*np.pi*f[pb1]*1e6,axis=1)*1e9
    c+=.04*np.maximum(np.ptp(gd,axis=1)-22,0)**2
    return c
def bounds(n):
    v=[]
    for k in range((n+1)//2):v += [(1075,1100) if k%2==0 else (1040,1090),(4,30),(.15,15)]
    v +=[(350,2000)]
    return np.array(v)
def optimize2(n,iterations=1800,popsize=100):
    lo,hi=bounds(n).T;dim=len(lo)
    pop=rng.random((popsize,dim))
    seed=next(k['x'] for k in json.loads((p.parent/'candidatos.json').read_text()) if k['n']==n)
    second=np.array([1088.277,29.413,1.1018,1057.592,29.872,12.6293,1075,26.498,13.2817,1042.374,4,.15,1092.094,24.547,1.1615,1300])
    for j,s in enumerate([seed,second]):
        norm=np.clip((np.array(s)-lo)/(hi-lo),0,1);pop[j*30:(j+1)*30]=np.clip(norm+rng.normal(0,.10,(30,dim)),0,1);pop[j*30]=norm
    def evaluate(x):return cost(lo+x*(hi-lo),n)
    score=evaluate(pop)
    for i in range(iterations):
        best=pop[np.argmin(score)];a,b,c=rng.integers(0,popsize,(3,popsize));F=rng.uniform(.4,.95,(popsize,1))
        donor=np.clip(pop[a]+F*(pop[b]-pop[c]),0,1)
        if i%3==0:donor=np.clip(pop+.55*(best-pop)+F*(pop[b]-pop[c]),0,1)
        cross=rng.random(pop.shape)<.7;cross[np.arange(popsize),rng.integers(dim,size=popsize)]=True
        trial=np.where(cross,donor,pop);cs=evaluate(trial);ok=cs<score;pop[ok]=trial[ok];score[ok]=cs[ok]
        if i%300==0:print(i,float(score.min()),flush=True)
    return lo+pop[np.argmin(score)]*(hi-lo),float(score.min())
if __name__=='__main__':
    x,c=optimize2(9);m=measure(x,9);m['cost']=c;m['x']=x.tolist()
    (p/'candidato_14MHz.json').write_text(json.dumps(m,indent=2));print(json.dumps(m,indent=2),flush=True)
