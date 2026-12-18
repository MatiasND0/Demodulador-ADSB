from pathlib import Path
import numpy as np, csv, json
p=Path(__file__).resolve().parent
def bvd(fs,fp,C0=2e-12,Q=1000):
    Ca=C0*((fp/fs)**2-1); La=1/((2*np.pi*fs)**2*Ca); Ra=2*np.pi*fs*La/Q
    return (Ra,La,Ca,C0)
params=[bvd(1090e6,1095e6),bvd(1085e6,1090e6)]
f=np.arange(900e6,1250e6+1,5000); w=2*np.pi*f
def z_bvd(q):
    R,L,C,C0=q
    return 1/(1j*w*C0+1/(R+1j*w*L+1/(1j*w*C)))
def db(x):return 20*np.log10(np.maximum(abs(x),1e-30))
def response(n):
    A=np.ones(f.shape,complex); B=np.zeros_like(A); C=B.copy(); D=A.copy()
    for i in range(n):
        z=z_bvd(params[i%2])
        if i%2==0:B,D=A*z+B,C*z+D
        else:A,C=A+B/z,C+D/z
    denominator=A+B/50+C*50+D
    return 2/denominator,(A+B/50-C*50-D)/denominator
def metrics(s21,s11):
    m=db(s21); r=db(s11); j=int(np.argmax(m)); peak=m[j]; half=peak-3
    lo=hi=j
    while lo>0 and m[lo]>=half:lo-=1
    while hi<len(m)-1 and m[hi]>=half:hi+=1
    a=np.interp(half,[m[lo],m[lo+1]],[f[lo],f[lo+1]])
    b=np.interp(half,[m[hi],m[hi-1]],[f[hi],f[hi-1]])
    delay=-np.gradient(np.unwrap(np.angle(s21)),2*np.pi*f)*1e9
    out=dict(peak_MHz=f[j]/1e6,peak_dB=peak,BW_3dB_MHz=(b-a)/1e6,f_low_MHz=a/1e6,f_high_MHz=b/1e6,S11_1090_dB=np.interp(1090e6,f,r),delay_1090_ns=np.interp(1090e6,f,delay))
    for mhz in [1030,1065,1085,1090,1095,1115]:out[f'S21_{mhz}_dB']=np.interp(mhz*1e6,f,m)
    return out
def fmt(v):return f'{v:.12g}'
def netlist(n):
    lines=['* Modelo BVD ilustrativo 50 ohm','Vg gen 0 AC 2','Rg gen in 50']; cur='in'
    for i in range(n):
        R,L,C,C0=params[i%2]; k=i+1
        nxt='out' if i==n-1 else f'n{k}'
        a,b=(cur,nxt) if i%2==0 else (cur,'0')
        lines.extend([f'R{k} {a} x{k} {fmt(R)}',f'L{k} x{k} y{k} {fmt(L)} Rser=0',f'Ca{k} y{k} {b} {fmt(C)}',f'C0{k} {a} {b} {fmt(C0)}'])
        if i%2==0:cur=nxt
    return '\n'.join(lines+['RL out 0 50','.ac lin 70001 900Meg 1250Meg','.options plotwinsize=0 numdgt=15','.end'])+'\n'
def schematic(n):
    lines=['Version 4.1','SHEET 1 2400 960']
    def wire(a,b,c,d):
        if (a,b)!=(c,d):lines.append(f'WIRE {c} {d} {a} {b}')
    def flag(x,y,s):lines.append(f'FLAG {x} {y} {s}')
    def sym(kind,x,y,rot,name,val):
        lines.extend([f'SYMBOL {kind} {x} {y} {rot}',f'SYMATTR InstName {name}',f'SYMATTR Value {val}'])
        if kind=='ind':lines.append('SYMATTR SpiceLine Rser=0')
    def hr(kind,x,y,name,val):
        sym(kind,x if kind=='cap' else x-16,y+16,'R270',name,fmt(val))
        return x+(64 if kind=='cap' else 80)
    def vr(kind,x,y,name,val):
        sym(kind,x-16,y if kind=='cap' else y-16,'R0',name,fmt(val))
        return y+(64 if kind=='cap' else 80)
    y=160; x=256
    sym('voltage',64,256,'R0','Vg','AC 2');wire(64,y,64,272);wire(64,352,64,416);flag(64,416,'0');flag(64,y,'gen')
    wire(64,y,128,y);wire(hr('res',128,y,'Rg',50),y,x,y);flag(x,y,'in')
    for i in range(n):
        R,L,C,C0=params[i%2]; k=i+1
        if i%2==0:
            end=x+416
            wire(x,y,x+32,y);wire(hr('res',x+32,y,f'R{k}',R),y,x+144,y)
            wire(hr('ind',x+144,y,f'L{k}',L),y,x+288,y);wire(hr('cap',x+288,y,f'Ca{k}',C),y,end,y)
            wire(x,y,x,320);wire(x,320,x+176,320);wire(hr('cap',x+176,320,f'C0{k}',C0),320,end,320);wire(end,320,end,y);x=end
        else:
            sx=x+64; cx=sx+128
            wire(x,y,sx,y);wire(sx,y,sx+192,y)
            wire(sx,y,sx,416);wire(sx,vr('res',sx,416,f'R{k}',R),sx,576)
            wire(sx,vr('ind',sx,576,f'L{k}',L),sx,704);wire(sx,vr('cap',sx,704,f'Ca{k}',C),sx,816)
            wire(sx,416,cx,416);wire(cx,416,cx,592);wire(cx,vr('cap',cx,592,f'C0{k}',C0),cx,816);wire(cx,816,sx,816);flag(sx,816,'0');x=sx+192
    xo=x+112;wire(x,y,xo,y);flag(xo,y,'out');wire(xo,y,xo,416);wire(xo,vr('res',xo,416,'RL',50),xo,816);flag(xo,816,'0')
    lines+= [f'TEXT 32 24 Left 2 ;SAW BVD - {n} resonadores - 50 ohm - modelo ilustrativo','TEXT 32 56 Left 2 ;V(out) = S21; V(in)-1 = S11','TEXT 32 864 Left 2 !.ac lin 70001 900Meg 1250Meg','TEXT 32 896 Left 2 !.options plotwinsize=0 numdgt=15']
    return '\n'.join(lines)+'\n'
results={n:response(n) for n in (3,5)}
metrics_all={str(n):metrics(*r) for n,r in results.items()}
(p/'resultados.json').write_text(json.dumps(metrics_all,indent=2))
with (p/'parametros.csv').open('w',newline='') as s:
    q=csv.writer(s);q.writerow(['tipo','fs_Hz','fp_Hz','Ra_ohm','La_H','Ca_F','C0_F','Q'])
    q.writerow(['serie',1090e6,1095e6,*params[0],1000]);q.writerow(['shunt',1085e6,1090e6,*params[1],1000])
for n,(s21,s11) in results.items():
    gd=-np.gradient(np.unwrap(np.angle(s21)),2*np.pi*f)*1e9
    np.savetxt(p/f'respuesta_{n}_resonadores.csv',np.column_stack([f,db(s21),db(s11),gd]),delimiter=',',header='frecuencia_Hz,S21_dB,S11_dB,retardo_ns',comments='',fmt='%.9g')
    (p/f'SAW_BVD_{n}_resonadores.cir').write_text(netlist(n),encoding='ascii')
    (p/f'SAW_BVD_{n}_resonadores.asc').write_text(schematic(n),encoding='ascii')
def svg_plot(lo,hi,name):
    x0,y0=78,60; wid,hei=810,480
    x=lambda v:x0+(v-lo)/(hi-lo)*wid
    y=lambda v:y0+(0-max(-80,min(0,v)))/80*hei
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="640"><rect width="100%" height="100%" fill="white"/><g font-family="Arial" fill="black" font-size="14">','<text x="470" y="28" font-size="20" text-anchor="middle">Filtro SAW BVD: respuesta de 3 y 5 resonadores</text>']
    for v in range(-80,1,10):
        yy=y(v);svg.append(f'<path d="M{x0} {yy}H{x0+wid}" stroke="#ddd"/><text x="{x0-10}" y="{yy+5}" text-anchor="end">{v}</text>')
    for v in np.linspace(lo,hi,9):
        xx=x(v);svg.append(f'<path d="M{xx} {y0}V{y0+hei}" stroke="#ddd"/><text x="{xx}" y="{y0+hei+20}" text-anchor="middle">{v:g}</text>')
    svg.append(f'<rect x="{x0}" y="{y0}" width="{wid}" height="{hei}" fill="none" stroke="black"/><text x="470" y="590" text-anchor="middle">Frecuencia (MHz)</text><text transform="translate(20 290) rotate(-90)" text-anchor="middle">Magnitud (dB)</text>')
    ids=np.flatnonzero((f>=lo*1e6)&(f<=hi*1e6));ids=ids[::max(1,len(ids)//4000)]
    for n,(s21,s11) in results.items():
        for k,signal in enumerate((s21,s11)):
            points=' '.join(f'{x(f[j]/1e6):.2f},{y(v):.2f}' for j,v in zip(ids,db(signal[ids])))
            color='#111' if k==0 else '#777'; dash=('', '5 4')[k] if n==3 else ('12 5','2 5')[k]
            svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="1.8" stroke-dasharray="{dash}"/>')
    svg.append('<text x="470" y="620" text-anchor="middle">Negro S21, gris S11. 3 resonadores: continua/puntos. 5: trazos largos/cortos.</text></g></svg>')
    (p/name).write_text('\n'.join(svg),encoding='utf-8')
svg_plot(1075,1105,'Respuesta_banda.svg');svg_plot(1000,1150,'Respuesta_amplia.svg')
readme="""# Filtro SAW BVD

Modelo electrico equivalente ilustrativo, no modelo del TFS1090F. Fuente: Gimenez Bonastre (2016), Sintesis de filtros acusticos, capitulo 2, secciones 2.1 y 2.4, https://hdl.handle.net/10803/399512; PDF en ../../../bibliografia/saw/Gimenez_Bonastre_2016_Sintesis_Filtros_Acusticos.pdf. Hipotesis del ejemplo: C0=2 pF, Q=1000, fs/fp serie=1090/1095 MHz, shunt=1085/1090 MHz. Ca=C0*((fp/fs)^2-1), La=1/((2*pi*fs)^2*Ca), Ra=2*pi*fs*La/Q. Z=1/(j*w*C0+1/(Ra+j*w*La+1/(j*w*Ca))). Se calculan las matrices ABCD de elementos serie y shunt, S21=2/(A+B/Z0+C*Z0+D), S11=(A+B/Z0-C*Z0-D)/(A+B/Z0+C*Z0+D).

Abrir los .asc de tres y cinco resonadores en LTspice, ejecutar AC. Graficar dB(V(out)) para S21, dB(V(in)-1) para S11. Fuente AC 2 V con Rg=RL=50 ohm. Los .cir reproducen las mismas conexiones. Ejecutar python simular_bvd.py (NumPy) para obtener parametros, CSV, JSON y graficos SVG.

Ancho a -3 dB relativo al maximo. Cinco resonadores repetidos no equivalen a una sintesis Chebyshev generalizada; Q y C0 son hipotesis sin validar fisicamente. El rechazo a 1030 MHz debe compararse con la mascara provisional, no inferirse del ancho de banda.

## Resultados
"""
for n,m in metrics_all.items():
    readme+=f"\n- {n} resonadores: S21(1090)={m['S21_1090_dB']:.3f} dB; S11(1090)={m['S11_1090_dB']:.3f} dB; BW relativo={m['BW_3dB_MHz']:.3f} MHz; S21(1030)={m['S21_1030_dB']:.3f} dB; pico {m['peak_MHz']:.3f} MHz."
(p/'README.md').write_text(readme,encoding='utf-8')
print(json.dumps(metrics_all,indent=2))
