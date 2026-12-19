from pathlib import Path
import re,subprocess,time,numpy as np,json
p=Path(__file__).resolve().parent
exe=r'C:\Program Files\ADI\LTspice\LTspice.exe'
asc=p/'TFS1090F_BVD_9_optimizado.asc';net=asc.with_suffix('.net');raw=asc.with_suffix('.raw')
def refresh(args,target,timeout):
    old=target.stat().st_mtime_ns if target.exists() else -1
    subprocess.run([exe,*args],cwd=p,check=True,timeout=timeout)
    for _ in range(250):
        if target.exists() and target.stat().st_mtime_ns!=old:break
        time.sleep(.1)
    time.sleep(1)
refresh(['-b','-netlist',str(asc)],net,45)
txt=net.read_text(errors='replace');print(txt,flush=True);assert 'NC_' not in txt
refresh(['-b','-run',str(net)],raw,90)
data=raw.read_bytes(); sep='Binary:\n'.encode('utf-16le')
if sep not in data:sep=b'Binary:\n'
head,bin=data.split(sep,1);hs=head.decode('utf-16le' if sep[1]==0 else 'utf-8')
nv=int(re.search(r'No. Variables:\s*(\d+)',hs).group(1)); npnt=int(re.search(r'No. Points:\s*(\d+)',hs).group(1))
vals=np.frombuffer(bin,dtype='<c16').reshape(npnt,nv)
idx={name.lower():int(i) for i,name in re.findall(r'^\s*(\d+)\s+(\S+)\s+\S+',hs,re.M)}
f=vals[:,0].real;s=20*np.log10(abs(vals[:,idx['v(out)']]));r=20*np.log10(abs(vals[:,idx['v(in)']]-1))
gd=-np.gradient(np.unwrap(np.angle(vals[:,idx['v(out)']])),2*np.pi*f)*1e9
gold=np.loadtxt(p/'respuesta_9_optimizado.csv',delimiter=',',skiprows=1)
err=float(np.max(abs(s-np.interp(f,gold[:,0],gold[:,1]))))
assert err<.01
b=(f>=1085e6)&(f<=1095e6)
out=dict(puntos=npnt,error_max_S21_dB=err,S21_1090_dB=float(np.interp(1090e6,f,s)),S11_1090_dB=float(np.interp(1090e6,f,r)),GD_ripple_PB1_ns=float(np.ptp(gd[b])))
(p/'verificacion_LTspice.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2),flush=True)
