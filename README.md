# SignalLab — Digital Communications Link Laboratory

An interactive, reproducible OFDM simulator for communications engineering portfolios. Explore how modulation, multipath, channel estimation and cyclic-prefix length affect receiver performance.

![SignalLab dashboard](docs/dashboard.png)

## Run locally

Requires Python 3.10+ and NumPy. No API keys, SDR hardware, frontend build step or paid services.

```bash
cd signallab
python -m venv .venv
source .venv/bin/activate
# Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python server.py
```

Open `http://localhost:3000` on the machine running the server. Change the port with `python server.py --port 3001`. This standard-library server is for local demonstrations, not production hosting. Stop it with Ctrl+C.

## What it demonstrates

- Gray-coded QPSK and 16-QAM with unit average constellation energy.
- 64-point unitary IFFT/FFT, 52 active tones, DC and guard tones nulled.
- Configurable cyclic prefix: 0, 4 or 16 samples.
- A unity AWGN channel or an eight-tap static complex multipath channel.
- Four full-band training symbols and least-squares channel estimation.
- Zero-forcing equalization using estimated or perfect channel knowledge, or no equalization.
- Hard decisions, bit-error rate, approximate 95% Wilson intervals, reference-symbol RMS EVM and channel-estimate NMSE.
- SNR sweeps, constellation and channel plots, waveform inspection, CSV/JSON exports and responsive controls.
- Independent seeded random streams for payload, training, channel and noise, preserving the channel when payload size or modulation changes.

## Try these experiments

1. **Clean baseline:** select QPSK, AWGN, perfect equalization. Run the SNR sweep. Compare the measured BER with the dashed analytical reference.
2. **Equalization:** select multipath, seed 42, CP 16 and 24 dB. Compare no equalization, perfect knowledge and training estimation.
3. **Prefix failure:** keep the same settings and reduce CP to 0. Look at EVM and BER. Repeat at higher SNR to see the residual interference.
4. **Modulation tradeoff:** compare QPSK and 16-QAM. Explain the payload-rate increase and tighter decision margins.
5. **Finite samples:** increase the number of symbols. Explain why zero errors still has a nonzero BER upper bound.

A sweep uses the controls at the moment you click **Run SNR sweep**. Its caption records that configuration; it stays visible if you subsequently run a different single-point experiment. JSON exports the last single-point result; CSV exports the last sweep.

## Validate and reproduce

```bash
python -m unittest discover -s tests -v
python benchmark.py
```

Validated with Python 3.12 and NumPy 2.3.5. Eight numerical tests cover symbol mapping, Gray neighbors, unit energy, QPSK theory, multipath recovery, inadequate prefix, deterministic results, stable channels across configurations and invalid inputs. The 0, 4 and 8 dB QPSK theory checks each use 416,000 bits and a five-standard-deviation tolerance.

The benchmark generates **48 experiments**, a CSV, configuration-complete JSON, [results report](docs/RESULTS.md) and standalone PNG/SVG BER plots. Matplotlib is optional for regenerating the figures; the measurements use only NumPy.

Optional browser verification, with a running server:

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tests/browser_check.py
```

The browser test uses system Chromium if available, otherwise Playwright Chromium. It verifies rendering, modulation switching, guided presets, SNR sweeps, actual JSON/CSV downloads, API rejection of invalid requests and layouts at 390, 768 and 1440 pixels.

## Model and interpretation

For one OFDM symbol, `x = IFFT(X, norm='ortho')`. The continuous burst, including prefixes, passes through linear convolution: `r = h * x + n`. Noise is circular complex Gaussian with `E[|n|²] = 10^(−EsN0_dB/10)` because active-carrier symbol energy is one and the FFT is unitary. The channel has unit tap energy; individual subcarriers still experience different gains. The sample-domain signal-to-noise ratio, excluding minor burst-edge effects, is `EsN0_dB + 10 log10(52/64)`.

With CP at least seven samples for the eight-tap channel, convolution becomes a per-subcarrier product after prefix removal. For known training value P, the estimate is the average of `Y/P` over four training symbols. Equalization divides data by the estimated or known frequency response. With insufficient CP this scalar model breaks down; even the “perfect” equalizer only knows H and does not cancel interference.

`BER = differing payload bits / generated payload bits`. EVM is the RMS error to the known transmitted constellation symbols, whose average energy is one. Channel NMSE compares the training estimate with the true response on active tones. Payload rate is generated bits divided by every transmitted complex sample, including training and CP; it is not successful goodput or a standards-compliant spectral-efficiency measurement.

The multipath coefficients have independent Gaussian real/imaginary components, exponentially decaying amplitude envelope `exp(−tap/3)` and normalization to unit tap energy. The same seeded realization persists for a whole run. The plots are not a fading-ensemble average. The first 320 plotted samples are the training portion of the burst, not a separately selected data segment.

**Limits:** uncoded, perfectly synchronized complex baseband; no carrier offset, timing recovery, Doppler, RF impairments or hardware measurements. Confidence bounds assume independent Bernoulli trials, which is approximate for correlated multipath/estimation errors. Zero errors means only that no errors were observed in the tested sample. Training does not use decision-directed tracking, comb pilots or interpolation. This is an educational OFDM design, not an implementation of Wi-Fi or 5G.

## Repository map

```text
simulator.py              Numerical transmit/channel/receive chain
server.py                 Local JSON API and static demo server
benchmark.py              Reproducible experiments and figure generation
web/                      Browser interface, no JS dependencies
tests/test_simulator.py   Numerical validation
tests/browser_check.py    Optional browser verification
results/                  CSV, JSON, PNG and SVG benchmark outputs
docs/RESULTS.md           Measured results and interpretation
docs/PORTFOLIO.md         CV bullets, learning plan and interview guide
```

[Portfolio guide →](docs/PORTFOLIO.md)
