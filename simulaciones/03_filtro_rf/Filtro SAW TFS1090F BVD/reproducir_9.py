from pathlib import Path
import numpy as np, json,csv,re,runpy,subprocess,time
p=Path(__file__).resolve().parent
# Each tuple: C0 pF, Ca pF, La nH, Ra ohm. Values supplied by Alan.
provided=np.array([[1.1018,.060363,354.32,1.864],[12.6293,.723503,31.30,.160],[13.2817,.662848,33.07,.172],[.1500,.001153,20211.70,101.827],[1.1615,.052800,402.24,2.123]])
params=[tuple(provided[min(i,8-i),[3,2,1,0]]*np.array([1,1e-9,1e-12,1e-12])) for i in range(9)]
Lmatch=40e-9; Rmatch=2*np.pi*1090e6*Lmatch/50
def fmt(x):return f'{x:.13g}'
def response(f):
    w=2*np.pi*np.asarray(f); A=np.ones(w.shape,complex); B=np.zeros_like(A); C=B.copy(); D=A.copy()
    def shunt(z):
        nonlocal A,C
        A,C=A+B/z,C+D/z
    def series(z):
        nonlocal B,D
        B,D=A*z+B,C*z+D
    shunt(Rmatch+1j*w*Lmatch)
    for i,(R,L,Ca,C0) in enumerate(params):
        z=1/(1j*w*C0+1/(R+1j*w*L+1/(1j*w*Ca)))
        (series if i%2==0 else shunt)(z)
    shunt(Rmatch+1j*w*Lmatch)
    den=A+B/50+C*50+D
    return 2/den,(A+B/50-C*50-D)/den
def db(x):return 20*np.log10(np.maximum(abs(x),1e-30))
def compute():
    f=np.arange(1010e6,1170e6+1,10000); s,r=response(f); a=-db(s); rl=-db(r)
    gd=-np.gradient(np.unwrap(np.angle(s)),2*np.pi*f)*1e9
    pb=(f>=1085e6)&(f<=1095e6);pb2=(f>=1083e6)&(f<=1097e6)
    m={'IL_1090_dB':float(np.interp(1090e6,f,a)), 'ILmax_PB1_dB':float(a[pb].max()),'ILmax_PB2_dB':float(a[pb2].max()),'ripple_PB1_dB':float(np.ptp(a[pb])),'RLmin_PB1_dB':float(rl[pb].min()),'RLmin_PB2_dB':float(rl[pb2].min()),'GD_ripple_PB1_ns':float(np.ptp(gd[pb])),'rej_1030_dB':float(np.interp(1030e6,f,a))}
    bands=[]
    for lo,hi,limit in [(10,1020,40),(1020,1040,45),(1040,1060,40),(1060,1065,30),(1115,1120,30),(1120,1700,40),(1700,2000,37),(2000,3000,32)]:
        ff=np.unique(np.r_[np.arange(lo*1e6,hi*1e6,1e5),hi*1e6]); h,_=response(ff); aa=-db(h); j=np.argmin(aa);bands.append(dict(lo_MHz=lo,hi_MHz=hi,limit_dB=limit,min_dB=float(aa[j]),freq_min_MHz=float(ff[j]/1e6),pass_model=bool(aa[j]>=limit)))
    m['mascara']=bands
    (p/'resultados_9_propuesto.json').write_text(json.dumps(m,indent=2))
    np.savetxt(p/'respuesta_9_propuesto.csv',np.column_stack([f,db(s),db(r),gd]),delimiter=',',header='frecuencia_Hz,S21_dB,S11_dB,retardo_ns',comments='',fmt='%.10g')
    return m
def netlist():
    lines=['* TFS1090F aproximacion BVD: 9 resonadores propuestos; 2 inductores de adaptacion shunt','Vg gen 0 AC 2','Rg gen in 50',f'Lmatch1 in 0 {fmt(Lmatch)} Rser={fmt(Rmatch)}'];cur='in'
    for i,(R,L,Ca,C0) in enumerate(params):
        k=i+1; nxt='out' if i==8 else f'n{k}';a,b=(cur,nxt) if i%2==0 else (cur,'0')
        lines +=[f'R{k} {a} x{k} {fmt(R)}',f'L{k} x{k} y{k} {fmt(L)} Rser=0',f'Ca{k} y{k} {b} {fmt(Ca)}',f'C0{k} {a} {b} {fmt(C0)}']
        if i%2==0:cur=nxt
    return '\n'.join(lines+[f'Lmatch2 out 0 {fmt(Lmatch)} Rser={fmt(Rmatch)}','RL out 0 50','.ac lin 16001 1010Meg 1170Meg','.options plotwinsize=0 numdgt=15','.end'])+'\n'
def schematic():
    lines=['Version 4.1','SHEET 1 4200 1000']
    def wire(a,b,c,d):
        if (a,b)!=(c,d):lines.append(f'WIRE {c} {d} {a} {b}')
    def flag(x,y,s):lines.append(f'FLAG {x} {y} {s}')
    def sym(kind,x,y,rot,name,val,extra=None):
        lines.extend([f'SYMBOL {kind} {x} {y} {rot}',f'SYMATTR InstName {name}',f'SYMATTR Value {val}'])
        if kind=='ind':lines.append('SYMATTR SpiceLine '+(extra or 'Rser=0'))
    def hr(kind,x,y,name,val):
        sym(kind,x if kind=='cap' else x-16,y+16,'R270',name,fmt(val));return x+(64 if kind=='cap' else 80)
    def vr(kind,x,y,name,val,extra=None):
        sym(kind,x-16,y if kind=='cap' else y-16,'R0',name,fmt(val),extra);return y+(64 if kind=='cap' else 80)
    y=160;x=400
    sym('voltage',64,256,'R0','Vg','AC 2');wire(64,y,64,272);wire(64,352,64,816);flag(64,816,'0');flag(64,y,'gen')
    wire(64,y,128,y);wire(hr('res',128,y,'Rg',50),y,272,y);wire(272,y,x,y);flag(272,y,'in')
    wire(272,y,272,416);wire(272,vr('ind',272,416,'Lmatch1',Lmatch,f'Rser={fmt(Rmatch)}'),272,816);flag(272,816,'0')
    for i,(R,L,Ca,C0) in enumerate(params):
        k=i+1
        if i%2==0:
            end=x+416
            wire(x,y,x+32,y);wire(hr('res',x+32,y,f'R{k}',R),y,x+144,y)
            wire(hr('ind',x+144,y,f'L{k}',L),y,x+288,y);wire(hr('cap',x+288,y,f'Ca{k}',Ca),y,end,y)
            wire(x,y,x,320);wire(x,320,x+176,320);wire(hr('cap',x+176,320,f'C0{k}',C0),320,end,320);wire(end,320,end,y);x=end
        else:
            sx=x+64;cx=sx+128;wire(x,y,sx,y);wire(sx,y,sx+192,y);wire(sx,y,sx,416)
            wire(sx,vr('res',sx,416,f'R{k}',R),sx,576);wire(sx,vr('ind',sx,576,f'L{k}',L),sx,704);wire(sx,vr('cap',sx,704,f'Ca{k}',Ca),sx,816)
            wire(sx,416,cx,416);wire(cx,416,cx,592);wire(cx,vr('cap',cx,592,f'C0{k}',C0),cx,816);wire(cx,816,sx,816);flag(sx,816,'0');x=sx+192
    xm=x+112;xo=xm+160
    wire(x,y,xm,y);wire(xm,y,xo,y);flag(xm,y,'out')
    wire(xm,y,xm,416);wire(xm,vr('ind',xm,416,'Lmatch2',Lmatch,f'Rser={fmt(Rmatch)}'),xm,816);flag(xm,816,'0')
    wire(xo,y,xo,416);wire(xo,vr('res',xo,416,'RL',50),xo,816);flag(xo,816,'0')
    lines += ['TEXT 32 24 Left 2 ;TFS1090F - modelo equivalente BVD propuesto - 9 resonadores y adaptacion shunt','TEXT 32 56 Left 2 ;V(out) = S21; V(in)-1 = S11; Z0=50 ohm','TEXT 32 864 Left 2 !.ac lin 16001 1010Meg 1170Meg','TEXT 32 896 Left 2 !.options plotwinsize=0 numdgt=15']
    return '\n'.join(lines)+'\n'
def svg(name,lo,hi,delay=False):
    f=np.linspace(lo,hi,4001);s,r=response(f*1e6)
    ys=[-np.gradient(np.unwrap(np.angle(s)),2*np.pi*f*1e6)*1e9] if delay else [db(s),db(r)]
    ymin,ymax=(0,150) if delay else (-90,0); w=850;h=420
    x=lambda v:75+(v-lo)/(hi-lo)*w
    y=lambda v:55+(ymax-np.clip(v,ymin,ymax))/(ymax-ymin)*h
    a=['<svg xmlns="http://www.w3.org/2000/svg" width="970" height="555"><rect width="100%" height="100%" fill="white"/><g font-family="Arial" font-size="14">',f'<text x="485" y="25" font-size="20" text-anchor="middle">TFS1090F - BVD propuesto - {"Retardo de grupo" if delay else "Respuesta de amplitud"}</text>']
    for v in np.linspace(ymin,ymax,10):
        a.append(f'<path d="M75 {y(v)}H925" stroke="#ddd"/><text x="65" y="{y(v)+5}" text-anchor="end">{v:.0f}</text>')
    for v in np.linspace(lo,hi,9):
        a.append(f'<path d="M{x(v)} 55V475" stroke="#ddd"/><text x="{x(v)}" y="495" text-anchor="middle">{v:.1f}</text>')
    for k,vals in enumerate(ys):
        pts=' '.join(f'{x(v):.2f},{y(z):.2f}' for v,z in zip(f,vals))
        a.append(f'<polyline points="{pts}" fill="none" stroke="{("#111","#777")[k]}" stroke-dasharray="{("","5 4")[k]}" stroke-width="2"/>')
    a.append(f'<rect x="75" y="55" width="850" height="420" fill="none" stroke="#000"/><text x="485" y="525" text-anchor="middle">Frecuencia (MHz) | {"Retardo (ns)" if delay else "S21 negro, S11 gris (dB)"}</text></g></svg>')
    (p/name).write_text('\n'.join(a),encoding='utf-8')
if __name__=='__main__':
    m=compute();print(json.dumps(m,indent=2),flush=True)
    (p/'TFS1090F_BVD_9_propuesto.asc').write_text(schematic(),encoding='ascii')
    (p/'TFS1090F_BVD_9_propuesto.cir').write_text(netlist(),encoding='ascii')
    with (p/'parametros_9_propuesto.csv').open('w',newline='') as file:
        writer=csv.writer(file);writer.writerow(['resonador','tipo','C0_F','Ca_F','La_H','Ra_ohm','fs_Hz','fp_Hz','Q'])
        for i,(R,L,Ca,C0) in enumerate(params):
            fs=1/(2*np.pi*np.sqrt(L*Ca));fp=fs*np.sqrt(1+Ca/C0)
            writer.writerow([i+1,'serie' if i%2==0 else 'shunt',C0,Ca,L,R,fs,fp,2*np.pi*fs*L/R])
    svg('Respuesta_9_banda.svg',1078,1102);svg('Respuesta_9_amplia.svg',1010,1170);svg('Retardo_9.svg',1083,1097,True);svg('Respuesta_9_10MHz_3GHz.svg',10,3000)
    readme="""# TFS1090F - modelo equivalente BVD de nueve resonadores

Reproduccion de los componentes equivalentes proporcionados por Alan, con cinco resonadores serie, cuatro shunt y dos inductores de adaptacion de 40 nH **en derivacion** en los puertos. El modelo sin adaptacion o con inductores serie no reproduce la perdida/rechazo comunicados. Se usa Rser=2*pi*1090e6*40e-9/50 (5.479 ohm), constante para LTspice; QL=50 nominal en f0. Q acustico nominal 1300; los valores de Ra, La y Ca estan redondeados tal como fueron proporcionados.

Fuente de limites: Microchip, TFS1090F v1.1, 28/07/2021, pp. 1-2, https://ww1.microchip.com/downloads/aemdocuments/documents/RFSP/ProductDocuments/DataSheets/TFS1090F.pdf . Modelo BVD: Gimenez Bonastre (2016), cap. 2, https://hdl.handle.net/10803/399512 .

Abrir TFS1090F_BVD_9_propuesto.asc en LTspice y ejecutar AC. Fuente 2 V AC con Rg=RL=50 ohm: S21=dB(V(out)); S11=dB(V(in)-1); retardo de grupo = -d(phi)/d(omega). El .cir es la netlist equivalente. Ejecutar python reproducir_9.py (NumPy) para regenerar resultados y curvas. La mascara de 10 MHz a 3 GHz se comprueba numericamente con paso 0.1 MHz; banda principal con paso 10 kHz. Candidatos.json contiene otros ajustes independientes, no forman parte del esquema proporcionado.

Modelo ilustrativo, no modelo oficial del dispositivo. Sin S2P complejos o informacion de la estructura interna no se identifica univocamente el TFS1090F. Los parasitos, modos espurios, dependencia de Q y tolerancias reales quedan sin validar. No demuestra fabricabilidad ni cumplimiento garantizado.
"""
    readme+='\n## Resultados de la reproduccion\n\n'+json.dumps(m,indent=2)+'\n'
    (p/'README.md').write_text(readme,encoding='utf-8')
