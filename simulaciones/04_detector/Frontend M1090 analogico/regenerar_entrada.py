from pathlib import Path
d=Path(__file__).resolve().parent
with (d.parent/'generados'/'rf_ideal_recibida.pwl').open() as src, (d/'entrada_12us.pwl').open('w') as out:
    for line in src:
        t,v=map(float,line.split())
        if t>12e-6: break
        print(f'{t:.12e} {v:.10e}',file=out)
