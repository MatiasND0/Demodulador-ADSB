"""Rehacer tablas y gráficos a partir de los .log y .raw que escribe LTspice.
Uso: python3 analizar.py   (CPython 3, biblioteca estándar).
"""
from pathlib import Path
import array, bisect, csv, html, math, re, sys
p=Path(__file__).resolve().parent
out=p/'resultados';out.mkdir(exist_ok=True)
def readlog(n):
 b=(p/(n+'.log')).read_bytes()
 return b.decode('utf-16le' if b'\x00' in b[:30] else 'utf-8').replace('\r','')
def load(n):
 b=(p/(n+'.raw')).read_bytes()
 utf=b'\x00' in b[:30]; enc='utf-16le' if utf else 'utf-8'
 h,d=b.split('Binary:\n'.encode(enc),1); hs=h.decode(enc); flags=re.search(r'Flags: (.*)',hs).group(1).split()
 assert 'double' in flags and 'fastaccess' not in flags, flags
 names=re.findall(r'^\s*\d+\s+(\S+)\s+(?:voltage|time)\s*$',hs,re.M)
 nv=int(re.search(r'No. Variables:\s*(\d+)',hs).group(1)); npt=int(re.search(r'No. Points:\s*(\d+)',hs).group(1))
 vals=array.array('d');vals.frombytes(d)
 if sys.byteorder=='big':vals.byteswap()
 assert len(names)==nv and len(vals)==nv*npt
 return {n.lower(): vals[i::nv] for i,n in enumerate(names)}
def axisline(xvals,yvals,xtick,ytick,xlbl,ylbl,heading,subheading,plots,note,name):
 W,H=960,560;L,T,R,B=96,105,895,455
 def fx(x):return L+(x-xvals[0])/(xvals[1]-xvals[0])*(R-L)
 def fy(y):return B-(y-yvals[0])/(yvals[1]-yvals[0])*(B-T)
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="560" viewBox="0 0 960 560"><rect width="960" height="560" fill="white"/><g font-family="DejaVu Sans, sans-serif" fill="#172f47">']
 def tx(x,y,t,size,anchor='start',bold=False,color='#172f47'):
  s.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{700 if bold else 400}">{html.escape(str(t))}</text>')
 def ln(x,y,x1,y1,color,width=1):s.append(f'<path d="M{x:.2f},{y:.2f} L{x1:.2f},{y1:.2f}" stroke="{color}" stroke-width="{width}" fill="none"/>')
 tx(48,43,heading,27,bold=True);tx(49,76,subheading,16);tx(L,98,ylbl,13)
 for xt in xtick: ln(fx(xt),T,fx(xt),B,'#e0e8ed');tx(fx(xt),B+22,f'{xt:g}',13,'middle')
 for yt in ytick: ln(L,fy(yt),R,fy(yt),'#d4dfe5');tx(L-9,fy(yt)+5,f'{yt:g}',13,'end')
 ln(L,B,R,B,'#637687');ln(L,T,L,B,'#637687');tx((L+R)/2,B+50,xlbl,16,'middle')
 for series,color,width,markers in plots:
  s.append('<polyline fill="none" stroke="'+color+'" stroke-width="'+str(width)+'" points="'+' '.join(f'{fx(x):.2f},{fy(y):.2f}' for x,y in series)+'"/>')
  if markers:
   for x,y in series:s.append(f'<circle cx="{fx(x):.2f}" cy="{fy(y):.2f}" r="4.5" fill="{color}"/>')
 tx(48,539,note,13);s.append('</g></svg>')
 (out/name).write_text('\n'.join(s),encoding='utf-8')
def writecsv(name,head,rows):
 with (out/name).open('w',newline='') as f:
  writer=csv.writer(f);writer.writerow(head);writer.writerows(rows)
cw=readlog('01_CW_1090')
def meas(m):
 b=cw.split('Measurement: '+m+'\n')[1].split('\n\n')[0]
 return [float(v) for v in re.findall(r'^\s*\d+\s+([\d.eE+-]+)\s+[0-9.eE+-]+\s+[0-9.eE+-]+\s*$',b,re.M)]
db=[float(x) for x in re.findall(r'\.step pin=([-\d.]+)',cw)]
v,vr=meas('rssi'),meas('vdiff_rms')
assert len(db)==len(v)==len(vr)==11
writecsv('transferencia.csv',['P_disponible_dBm','Vout_promedio_V','V_diferencial_rms_V'],zip(db,v,vr))
w=load('02_PPM_1090');t=w['time'];y=w['v(vout)'];gate=w['v(gate)']
logs=readlog('02_PPM_1090')
base=float(re.search(r'base: AVG\(v\(vout\)\)=([\d.e-]+)',logs).group(1))
top=float(re.search(r'top: AVG\(v\(vout\)\)=([\d.e-]+)',logs).group(1))
def cross(a,b,threshold,rising):
 for i in range(bisect.bisect_left(t,a),bisect.bisect_right(t,b)):
  if i and ((y[i-1] < threshold <= y[i]) if rising else (y[i-1] > threshold >= y[i])):
   return t[i-1]+(threshold-y[i-1])/(y[i]-y[i-1])*(t[i]-t[i-1])
 raise RuntimeError('No hubo cruce')
rows=[]
for start in [0.2e-6,1.2e-6,2.7e-6]:
 end=start+.5e-6
 tr=[cross(start-2e-9,start+.2e-6,base+f*(top-base),True) for f in [.1,.5,.9]]
 tf=[cross(end-2e-9,end+.2e-6,base+f*(top-base),False) for f in [.9,.5,.1]]
 rows.append([(start-.5e-9)*1e6,(tr[-1]-tr[0])*1e9,(tf[-1]-tf[0])*1e9,(tf[1]-tr[1])*1e9,(tr[1]-(start-.5e-9))*1e9])
assert all(30<r[1]<60 and 30<r[2]<60 and 460<r[3]<540 for r in rows)
writecsv('tiempos.csv',['inicio_gate_50pct_us','subida_10_90_ns','bajada_90_10_ns','ancho_Vout_50pct_ns','retardo_gate_a_Vout_50pct_ns'],rows)
def interp(x,vec):
 i=bisect.bisect_left(t,x)
 if i==0:return vec[0]
 if i==len(t):return vec[-1]
 return vec[i-1]+(vec[i]-vec[i-1])*(x-t[i-1])/(t[i]-t[i-1])
reduced=[(i*0.002,interp(i*2e-9,gate),interp(i*2e-9,y)) for i in range(1751)]
writecsv('pulsos_video.csv',['t_us','gate','Vout_V'],reduced)
writecsv('portadora_muestra.csv',['t_ns','Vdiff_RF_V'],((t[i]*1e9,w['v(inhi)'][i]-w['v(inlo)'][i]) for i in range(bisect.bisect_left(t,340e-9),bisect.bisect_right(t,346e-9))))
axisline((-76,1),(.30,1.70),[-75,-60,-50,-40,-30,-20,-10,0],[.4,.6,.8,1,1.2,1.4,1.6],'Potencia disponible del generador (dBm)','VOUT (V)','Transferencia del detector','Portadora de 1090 MHz · potencia de fuente referida a 50 Ω · circuito de medida (RSSI)',[(list(zip(db,v)),'#12698a',3,True)],'LTspice · modelo comportamental nominal; los puntos por debajo de −67 dBm son exploratorios.','transferencia.svg')
axisline((0,3.5),(.35,.60),[0,.5,1,1.5,2,2.5,3,3.5],[.35,.4,.45,.5,.55,.60],'Tiempo (µs)','VOUT (V)','Respuesta a pulsos de 500 ns','RF de 1090 MHz · −61 dBm durante el pulso · entrada apagada entre pulsos',[( [(tt,yy) for tt,gg,yy in reduced],'#12698a',3,False)],'LTspice · la línea de base surge del piso supuesto del modelo; no es el ruido de una medición.','pulsos.svg')
print('BASE',base,'TOP',top,'TIEMPOS',rows)
