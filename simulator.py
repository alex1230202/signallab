"""Reproducible, complex-baseband OFDM link. Only dependency: NumPy."""
from dataclasses import dataclass, asdict
import math
import numpy as np

NFFT = 64
ACTIVE = np.r_[np.arange(1, 27), np.arange(38, 64)]
TRAINING = 4

@dataclass
class Config:
    modulation: str = 'QPSK'
    channel: str = 'multipath'
    equalizer: str = 'training'
    snr_db: float = 18.0
    cp: int = 16
    symbols: int = 400
    seed: int = 42

    def validate(self):
        if self.modulation not in ('QPSK', '16-QAM'): raise ValueError('Unknown modulation')
        if self.channel not in ('awgn', 'multipath'): raise ValueError('Unknown channel')
        if self.equalizer not in ('training', 'perfect', 'none'): raise ValueError('Unknown equalizer')
        if self.cp not in (0, 4, 16): raise ValueError('CP must be 0, 4 or 16')
        if not math.isfinite(self.snr_db) or not -5 <= self.snr_db <= 40: raise ValueError('SNR must be -5 to 40 dB')
        if type(self.symbols) is not int or not 10 <= self.symbols <= 4000: raise ValueError('Symbols must be 10 to 4000')
        if type(self.seed) is not int or not 0 <= self.seed <= 2**32-1: raise ValueError('Invalid seed')


def constellation(modulation):
    k = 2 if modulation == 'QPSK' else 4
    labels = ((np.arange(2**k)[:, None] >> np.arange(k-1, -1, -1)) & 1).astype(np.uint8)
    if k == 2:
        points = ((2*labels[:, 0].astype(float)-1) + 1j*(2*labels[:, 1].astype(float)-1))/np.sqrt(2)
    else:
        levels = np.array([-3, -1, 3, 1])  # Gray-coded 00,01,10,11
        points = (levels[2*labels[:, 0]+labels[:, 1]] + 1j*levels[2*labels[:, 2]+labels[:, 3]])/np.sqrt(10)
    return points, labels


def modulate(bits, modulation):
    points, labels = constellation(modulation)
    k = labels.shape[1]
    indices = bits.reshape(-1, k) @ (2**np.arange(k-1, -1, -1))
    return points[indices]


def demodulate(samples, modulation):
    points, labels = constellation(modulation)
    return labels[np.argmin(abs(samples.reshape(-1, 1)-points)**2, axis=1)].ravel()


def wilson(errors, total):
    p, z = errors/total, 1.959963984540054
    denom = 1+z*z/total
    center = (p+z*z/(2*total))/denom
    delta = z*math.sqrt(p*(1-p)/total+z*z/(4*total*total))/denom
    return [max(0, center-delta), min(1, center+delta)]


def simulate(config=None, include_plots=True):
    c = config or Config()
    c.validate()
    bit_rng, train_rng, channel_rng, noise_rng = [np.random.default_rng(s) for s in np.random.SeedSequence(c.seed).spawn(4)]
    points, labels = constellation(c.modulation)
    k = labels.shape[1]
    bits = bit_rng.integers(0, 2, c.symbols*len(ACTIVE)*k, dtype=np.uint8)
    payload = modulate(bits, c.modulation).reshape(c.symbols, -1)
    train = train_rng.choice(np.array([-1., 1.]), len(ACTIVE)).astype(complex)
    grid = np.zeros((c.symbols+TRAINING, NFFT), complex)
    grid[:TRAINING, ACTIVE] = train
    grid[TRAINING:, ACTIVE] = payload
    wave = np.fft.ifft(grid, axis=1, norm='ortho')
    tx = np.concatenate((wave[:, -c.cp:], wave), axis=1) if c.cp else wave
    tx = tx.ravel()
    if c.channel == 'awgn':
        h = np.array([1.+0j])
    else:
        h = (channel_rng.normal(size=8)+1j*channel_rng.normal(size=8))*np.exp(-np.arange(8)/3)
        h /= np.linalg.norm(h)
    true_h = np.fft.fft(h, NFFT)
    noise_var = 10**(-c.snr_db/10)  # Es=1 per active subcarrier; unitary FFT
    rx = np.convolve(tx, h)[:len(tx)]
    rx += np.sqrt(noise_var/2)*(noise_rng.normal(size=len(tx))+1j*noise_rng.normal(size=len(tx)))
    frames = rx.reshape(-1, NFFT+c.cp)[:, c.cp:]
    observed = np.fft.fft(frames, axis=1, norm='ortho')[:, ACTIVE]
    estimate = (observed[:TRAINING]/train).mean(axis=0)
    response = {'training': estimate, 'perfect': true_h[ACTIVE], 'none': np.ones(len(ACTIVE))}[c.equalizer]
    # Bounded zero-forcing division only protects against exact numerical zeros.
    safe = np.where(abs(response) < 1e-12, 1e-12+0j, response)
    recovered = observed[TRAINING:]/safe
    decoded = demodulate(recovered.ravel(), c.modulation)
    errors = int(np.count_nonzero(bits != decoded))
    evm = float(np.sqrt(np.mean(abs(recovered-payload)**2)))
    metrics = {
        'bits': int(bits.size), 'errors': errors, 'ber': errors/bits.size,
        'ber_ci95': wilson(errors, bits.size), 'evm_percent': 100*evm,
        'payload_bits_per_sample': bits.size/len(tx),
        'channel_nmse_db': float(10*np.log10(max(float(np.mean(abs(estimate-true_h[ACTIVE])**2)/np.mean(abs(true_h[ACTIVE])**2)), 1e-30))),
        'cp_sufficient': c.cp >= len(h)-1,
        'sample_snr_db': c.snr_db+10*math.log10(len(ACTIVE)/NFFT),
    }
    result = {'config': asdict(c), 'metrics': metrics}
    if include_plots:
        def pairs(v): return np.column_stack((v.real, v.imag)).tolist()
        # Signed subcarrier ordering for frequency response.
        order = np.argsort(np.fft.fftfreq(NFFT)[ACTIVE])
        result['plots'] = {
            'constellation': pairs(recovered.ravel()[:1800]), 'ideal': pairs(points),
            'carriers': (np.fft.fftfreq(NFFT)[ACTIVE][order]*NFFT).astype(int).tolist(),
            'true_channel_db': (20*np.log10(np.maximum(abs(true_h[ACTIVE][order]), 1e-8))).tolist(),
            'estimated_channel_db': (20*np.log10(np.maximum(abs(estimate[order]), 1e-8))).tolist(),
            'tx_real': tx.real[:320].tolist(), 'rx_real': rx.real[:320].tolist(),
            'taps': abs(h).tolist(),
        }
    return result


def sweep(config=None):
    c = config or Config()
    rows = []
    for snr in range(0, 29, 4):
        cfg = Config(**{**asdict(c), 'snr_db': snr})
        m = simulate(cfg, False)['metrics']
        rows.append({'snr_db': snr, **m, 'qpsk_awgn_reference': 0.5*math.erfc(math.sqrt(10**(snr/10)/2))})
    return {'config': asdict(c), 'rows': rows}
