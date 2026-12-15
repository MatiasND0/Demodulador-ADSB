# Centered U-slot exploration

Fixed FR4: h = 1.6 mm, er = 4.4, tanD = 0.02, board 96 × 96 mm, centered probe X = 0.

Hypothesis: a narrow tall U adds a tongue resonance without strongly detouring the outer patch's Y-current. The reference U 40 × 20 mm gave minima near 700 / 1364 MHz, a ratio much too large.

## uc_tall1 — rejected by numerical guard

W = 84, L = 63, U axis width = 12, height = 40, bottom = −25, gap = 1.5, feed Y = −29 mm; mesh 3 mm, 2 threads, end criterion 1e−3.

Stopped at 20,235 steps / 18.21 ns / −33.79 dB. It FAILED the global passivity guard: max |S11| = 1.0366 at 622 MHz. Raw diagnostic minima: 740 MHz / −6.26 dB and 1114 MHz / −15.14 dB. Raw target S11: −0.088 dB at 930 MHz and −5.62 dB at 1090 MHz. These are not accepted results.

## uc_tall2 — accepted simulation, failed antenna

Command:

```bash
./run.sh --name uc_tall2 --width 84 --length 64.5 --slot-width 12 --slot-height 32 --slot-bottom -25 --slot-gap 1.5 --feed -20 --mesh 3 --threads 1 --engine cpu --end-criteria .0001 --steps 160000
```

Completed 25,090 timesteps, −41.63 dB energy, 116.9 s, 406,782 cells; global passivity guard passed.

| Frequency | S11 | Input impedance |
|---|---:|---:|
| 930 MHz | −1.527 dB | 36.56 − j131.05 Ω |
| 1090 MHz | −4.758 dB | 180.07 + j34.19 Ω |

Strongest minimum: 1058 MHz / −7.917 dB. Does NOT meet the target. Moving the feed inside the tongue changed the modal impedances strongly; this combination is not competitive with the off-axis families.

No additional runs scheduled, because the off-axis families already have promising two-band candidates and the CPU is needed for validation.

No fine-mesh or hardware validation performed on this failed family. Its data must not be presented as a successful design.
