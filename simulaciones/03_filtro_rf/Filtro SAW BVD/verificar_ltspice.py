import subprocess,re,numpy as np,json,time
from pathlib import Path
p=Path(__file__).resolve().parent
exe=r'C:\Program Files\ADI\LTspice\LTspice.exe'
out={}
for n in (3,5):
    asc=p/f'SAW_BVD_{n}_resonadores.asc'; net=asc.with_suffix('.net')
    old=net.stat().st_mtime_ns if net.exists() else -1
    subprocess.run([exe,'-b','-netlist',str(asc)],cwd=p,timeout=35,check=True)
    for _ in range(100):
        if net.exists() and net.stat().st_mtime_ns!=old:break
        time.sleep(.1)
    time.sleep(.5)
    print(net.read_text(errors='replace'),flush=True)
    assert 'NC_' not in net.read_text(errors='replace')
    raw=net.with_suffix('.raw'); old=raw.stat().st_mtime_ns if raw.exists() else -1
    subprocess.run([exe,'-b','-run',str(net)],cwd=p,timeout=60,check=True)
    for _ in range(200):
        if raw.exists() and raw.stat().st_mtime_ns!=old and raw.stat().st_size>1000000:break
        time.sleep(.1)
    time.sleep(1)
    data=raw.read_bytes()
    sep='Binary:\n'.encode('utf-16le')
    if sep not in data:sep=b'Binary:\n'
    head,bin=data.split(sep,1); hs=head.decode('utf-16le' if sep[1]==0 else 'utf-8')
    nv=int(re.search(r'No. Variables:\s*(\d+)',hs).group(1)); npnt=int(re.search(r'No. Points:\s*(\d+)',hs).group(1))
    vals=np.frombuffer(bin,dtype='<c16').reshape(npnt,nv)
    idx={name.lower():int(i) for i,name in re.findall(r'^\s*(\d+)\s+(\S+)\s+\S+',hs,re.M)}
    freq=vals[:,0].real
    s21=20*np.log10(abs(vals[:,idx['v(out)']])); s11=20*np.log10(abs(vals[:,idx['v(in)']]-1))
    gold=np.loadtxt(p/f'respuesta_{n}_resonadores.csv',delimiter=',',skiprows=1)
    err=float(np.max(abs(s21-np.interp(freq,gold[:,0],gold[:,1]))))
    out[str(n)]={'puntos':npnt,'error_max_S21_dB':err,'S21_1090_dB':float(np.interp(1090e6,freq,s21)),'S11_1090_dB':float(np.interp(1090e6,freq,s11))}
    assert err<.1
(p/'verificacion_LTspice.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
