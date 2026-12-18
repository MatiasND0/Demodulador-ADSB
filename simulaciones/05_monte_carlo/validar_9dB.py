"""Ensayo PPM condicionado a sincronismo conocido. Requiere Python y NumPy."""
import numpy as np

rng = np.random.default_rng(1090)
fs = 40e6
half = 20  # muestras en 500 ns
guard = 8
size = (240 + 2*guard)*half
freq = np.fft.fftfreq(size, 1/fs)
fc = np.sqrt(1085*1095)*1e6
rf = fc + freq
u = (rf - fc**2/rf)/12525763.88181
p = 1j*u
H = 1/(1+2*p+2*p**2+p**3)
# Detector logaritmico instantaneo y RC de 47 ns con retencion de orden cero.
alpha = np.exp(-1/(47e-9*fs))
rc = (1-alpha)/(1-alpha*np.exp(-2j*np.pi*freq/fs))
delay = 4  # 100 ns para RF y RC
start = guard*half + delay
thresholds = np.arange(1, 8.01, .25)  # dB sobre potencia media de ruido RF

def simulate(snr):
    bits = rng.integers(0,2,(50,112))
    slots = np.zeros((50,240))
    slots[:,[0,2,7,9]]=1
    slots[:,16::2]=bits
    slots[:,17::2]=1-bits
    x = np.repeat(np.pad(slots,((0,0),(guard,guard))),half,axis=1)
    z = rng.normal(size=x.shape) + 1j*rng.normal(size=x.shape)
    z /= np.sqrt(2*np.mean(abs(H)**2))
    y = np.fft.ifft(np.fft.fft(x*10**(snr/20)+z)*H)
    video = np.fft.ifft(np.fft.fft(20*np.log10(abs(y)))*rc).real
    halves = video[:,start:start+240*half].reshape(50,240,half)
    # Al menos 11 de 20 muestras por encima del umbral.
    votes = np.partition(halves,9,axis=2)[:,:,9]
    # Intervalo de umbrales que reproduce todas las mitades de la trama.
    for values in (halves[:,:,half//2], votes):
        low = np.where(slots==0,values,-np.inf).max(axis=1)
        high = np.where(slots==1,values,np.inf).min(axis=1)
        yield (low[:,None]<=thresholds) & (thresholds<high[:,None])

def run(snr, batches):
    return np.concatenate([np.stack(list(simulate(snr))) for _ in range(batches)],axis=1)

if __name__ == "__main__":
    train=run(9,10)
    idx=train.mean(axis=1).argmax(axis=1)
    print("Umbrales entrenados a 9 dB, centro y mayoria:",thresholds[idx])
    for snr in (9,8,10):
        test=run(snr,40)
        counts=test[np.arange(2),:,idx].sum(axis=1)
        print(snr,"dB, tramas exactas de 2000:",counts)
