import numpy as np, json, csv, time
from pathlib import Path
p=Path(__file__).resolve().parent
rng=np.random.default_rng(1090)
# Approximate reading of the blue trace, datasheet v1.1 p.2. Not measured S2P.
trace=np.array([[1065,-50],[1068,-38],[1070,-30],[1072,-22],[1074,-12],[1076,-5],[1078,-3],[1080,-2.4],[1083,-1.7],[1085,-1.6],[1090,-1.7],[1095,-1.7],[1097,-1.8],[1100,-2.6],[1102,-4],[1104,-9],[1106,-18],[1108,-29],[1110,-40],[1112,-50],[1115,-60]])
# The graphical values are deliberately weak constraints; the published envelope is primary.
f=np.unique(np.r_[np.arange(1010,1170.01,2),np.arange(1070,1112.01,.5),np.arange(1083,1097.01,.5),trace[:,0]])
w=2*np.pi*f[None,:]*1e6
pb1=(f>=1085)&(f<=1095);pb2=(f>=1083)&(f<=1097)
stop=np.where(f<=1020,40,np.where(f<=1040,45,np.where(f<=1060,40,np.where(f<=1065,30,np.where(f>=1120,40,np.where(f>=1115,30,0))))))
sample=np.searchsorted(f,trace[:,0])
def model(x,n,fMHz):
    x=np.atleast_2d(x); fMHz=np.asarray(fMHz)
    ww=2*np.pi*fMHz[None,:]*1e6
    m=(n+1)//2; q=x[:,-1,None]
    A=np.ones((len(x),len(fMHz)),complex); B=np.zeros_like(A); C=B.copy(); D=A.copy()
    for i in range(n):
        k=min(i,n-1-i); fs=x[:,3*k,None]*1e6; delta=x[:,3*k+1,None]*1e6; c0=x[:,3*k+2,None]*1e-12
        ca=c0*((1+delta/fs)**2-1); la=1/((2*np.pi*fs)**2*ca); ra=2*np.pi*fs*la/q
        z=1/(1j*ww*c0+1/(ra+1j*ww*la+1/(1j*ww*ca)))
        if i%2==0:B,D=A*z+B,C*z+D
        else:A,C=A+B/z,C+D/z
    den=A+B/50+C*50+D
    return 2/den,(A+B/50-C*50-D)/den
def db(v):return 20*np.log10(np.maximum(np.abs(v),1e-30))
def cost(x,n):
    h,r=model(x,n,f); a=-db(h); rl=-db(r)
    # Weight passband flatness and return loss, then near stopband.
    c=4*np.mean((a[:,pb1]-1.6)**2,axis=1)+2*np.mean(np.maximum(a[:,pb2]-1.9,0)**2,axis=1)
    c+=8*np.mean(np.maximum(a[:,pb1]-3,0)**2,axis=1)+8*np.mean(np.maximum(a[:,pb2]-3.5,0)**2,axis=1)
    c+=5*np.maximum(np.ptp(a[:,pb1],axis=1)-.4,0)**2
    c+=.14*np.mean(np.maximum(17-rl[:,pb1],0)**2,axis=1)+.35*np.mean(np.maximum(12-rl[:,pb1],0)**2,axis=1)
    c+=.5*np.mean(np.maximum(stop[stop>0]-a[:,stop>0],0)**2,axis=1)
    # Shape of passband shoulders and stopband; clip deep minima to avoid fitting noise.
    c+=.07*np.mean((np.minimum(65,a[:,sample])+trace[:,1])**2,axis=1)
    phase=np.unwrap(np.angle(h[:,pb1]),axis=1); gd=-np.gradient(phase,2*np.pi*f[pb1]*1e6,axis=1)*1e9
    c+=.01*np.maximum(np.ptp(gd,axis=1)-25,0)**2
    return c
def bounds(n):
    v=[]
    for k in range((n+1)//2):
        v+= [(1083,1098) if k%2==0 else (1060,1086),(8,35),(.15,8)]
    v +=[(350,2500)]
    return np.array(v)
def optimize(n,iterations=1250,popsize=90):
    b=bounds(n); dim=len(b); lo,hi=b.T
    pop=rng.random((popsize,dim)); seed=[]
    for k in range((n+1)//2):
        seed += [1090 if k%2==0 else 1076,16,2]
    seed +=[1000]
    norm=(np.array(seed)-lo)/(hi-lo);pop[:popsize//2]=np.clip(norm+rng.normal(0,.13,(popsize//2,dim)),0,1)
    def evaluate(x):return cost(lo+x*(hi-lo),n)
    score=evaluate(pop)
    for i in range(iterations):
        best=pop[np.argmin(score)]
        a,b1,c=rng.integers(0,popsize,(3,popsize))
        F=rng.uniform(.45,.95,(popsize,1)); donor=np.clip(pop[a]+F*(pop[b1]-pop[c]),0,1)
        if i%3==0:donor=np.clip(pop+.55*(best-pop)+F*(pop[b1]-pop[c]),0,1)
        cross=rng.random(pop.shape)<.7;cross[np.arange(popsize),rng.integers(dim,size=popsize)]=True
        trial=np.where(cross,donor,pop);cs=evaluate(trial)
        ok=cs<score;pop[ok]=trial[ok];score[ok]=cs[ok]
        if i%250==0:print(n,i,float(score.min()),flush=True)
    return lo+pop[np.argmin(score)]*(hi-lo),float(score.min())
def measure(x,n):
    ff=np.arange(1010,1170.001,.02);h,r=model(x,n,ff); a=-db(h[0]); rl=-db(r[0]); pb=(ff>=1085-1e-8)&(ff<=1095+1e-8); pb2=(ff>=1083-1e-8)&(ff<=1097+1e-8)
    gd=-np.gradient(np.unwrap(np.angle(h[0])),2*np.pi*ff*1e6)*1e9
    out={'n':n,'IL_1090_dB':float(np.interp(1090,ff,a)),'ILmax_PB1_dB':float(a[pb].max()),'ripple_PB1_dB':float(np.ptp(a[pb])),'RLmin_PB1_dB':float(rl[pb].min()),'ILmax_PB2_dB':float(a[pb2].max()),'RLmin_PB2_dB':float(rl[pb2].min()),'GD_ripple_PB1_ns':float(np.ptp(gd[pb])),'rej_1030_dB':float(np.interp(1030,ff,a)),'rej_1065_dB':float(np.interp(1065,ff,a)),'rej_1115_dB':float(np.interp(1115,ff,a))}
    for start,end in [(1010,1020),(1020,1040),(1040,1060),(1060,1065),(1115,1120),(1120,1170)]:
        mask=(ff>=start-1e-8)&(ff<=end+1e-8);out[f'rej_min_{start}_{end}_dB']=float(a[mask].min())
    return out
if __name__=='__main__':
    rows=[]
    for n in (7,9,11):
        x,c=optimize(n)
        m=measure(x,n);m['cost']=c;m['x']=x.tolist();rows.append(m)
        (p/'candidatos.json').write_text(json.dumps(rows,indent=2));print(json.dumps(m),flush=True)
