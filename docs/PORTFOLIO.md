# Turn SignalLab into a project you can defend

This project targets junior communications, DSP, wireless systems and test/validation roles. The implementation is AI-assisted. Read the source, run the experiments and make a meaningful extension before presenting it as work you own. Describe your contribution accurately; do not claim RF deployment, standards compliance or independent implementation you have not performed.

## Suggested CV entry

**SignalLab — OFDM Link Simulation & Performance Analysis**  
Python, NumPy, digital communications, DSP, Monte Carlo simulation, JavaScript

After reproducing and understanding the results, adapt these bullets to your actual contribution:

- Analyzed a 64-subcarrier OFDM link with Gray-coded QPSK/16-QAM, multipath propagation, least-squares channel estimation and zero-forcing equalization.
- Reproduced 48 seeded link experiments and validated QPSK AWGN BER against analytical predictions using 416,000 bits per operating point.
- Evaluated cyclic-prefix and equalization tradeoffs; at 24 dB Es/N₀ on the seeded multipath channel, measured 3 bit errors in 416,000 bits with CP 16 versus 4,270 without a prefix.
- Used an interactive receiver dashboard to inspect constellation distortion, channel response, EVM and BER, with reproducible CSV/JSON exports.

The figures above refer to seed 42, 4,000 QPSK symbols, training-based equalization and this simulation model. Keep those conditions with any numerical claim. Measured improvements are not hardware performance or universal fading results. If you add features, describe what you implemented and how you validated it.

## A practical learning sequence

1. **Trace one symbol:** inspect `constellation`, `modulate` and `demodulate`; calculate one QPSK and one 16-QAM example by hand. Explain the Gray labels and energy normalization.
2. **Trace the burst:** follow the grid, IFFT, CP insertion, convolution, CP removal and FFT. Draw the chain without using the README.
3. **Reproduce evidence:** run the tests and benchmark; pick three CSV rows and explain their BER, EVM and sample counts.
4. **Challenge the assumptions:** disable equalization and remove the CP. Explain the resulting plots before changing SNR.
5. **Make an extension:** implement one of the items below, add a meaningful numerical check, and document your own results and decisions.
6. **Present it:** prepare a three-minute demo and a one-page summary linking the repository, reproducible measurements and limitations.

## Useful extensions, in increasing scope

- **MMSE equalization:** compare regularization against zero forcing near deep fades; discuss how EVM and hard-decision BER may tell different stories.
- **Ensemble fading study:** aggregate many independent bursts/channel seeds; use burst-level uncertainty estimates rather than counting correlated bits as fully independent.
- **Channel coding:** add a convolutional encoder, soft demapper and Viterbi decoder; compare equal net rates and define Eb/N₀ with coding and overhead explicitly.
- **Synchronization:** introduce carrier-frequency and timing offsets; implement preamble-based acquisition and quantify residual EVM.
- **SDR demonstration:** replay and receive a waveform with suitable hardware, within the applicable radio rules; account for gain, clipping, sampling offset and calibration. Hardware work has not been done here.

## Questions you should be able to answer

**Why does OFDM help in multipath?** With a sufficient CP and a static channel, the FFT diagonalizes the circular convolution, allowing scalar equalization per subcarrier. OFDM does not remove fading or noise.

**Why seven prefix samples for eight taps?** The longest channel delay is L−1 samples. A sufficient prefix protects the useful FFT interval from the previous symbol. Timing alignment is assumed here.

**Why can a perfect equalizer still fail?** Zero forcing amplifies noise on weak subcarriers. With insufficient CP, knowing the frequency response does not eliminate inter-symbol/inter-carrier interference.

**What is the distinction between Es/N₀ and Eb/N₀?** For uncoded data tones without overhead, Es = log₂(M) × Eb. Including CP, training and coding requires a stated energy accounting convention.

**How is the estimate formed?** Divide received known training tones by their transmitted values and average across four training symbols. The static-channel assumption permits reusing the estimate for the data burst.

**Why can no equalization produce BER above 0.5?** A fixed channel can rotate labels systematically into incorrect decisions. Independent random guessing gives 0.5; systematic inversion can be worse.

**Does zero measured BER prove reliability?** No. It provides a finite-sample bound, and correlated errors weaken naive independent-bit uncertainty assumptions.

**Is this 5G?** No. It demonstrates building blocks used in modern multicarrier systems, without 5G numerology, coding, framing, resource scheduling or RF validation.

## Three-minute demo script

- 0:00–0:30: state the engineering question: how do noise, multipath and CP length affect an OFDM receiver?
- 0:30–1:00: show the QPSK AWGN reference and measured BER sweep.
- 1:00–1:45: enable multipath, compare equalizers and explain the constellation/channel plot.
- 1:45–2:15: remove CP and explain why increasing SNR cannot undo the model violation.
- 2:15–3:00: show exported evidence, test strategy, limitations and the extension you personally implemented.
