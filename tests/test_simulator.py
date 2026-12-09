import math
import unittest
import numpy as np
from simulator import Config, constellation, modulate, demodulate, simulate

class LinkTests(unittest.TestCase):
    def test_all_constellation_labels_roundtrip_and_energy(self):
        for mode in ('QPSK', '16-QAM'):
            points, labels = constellation(mode)
            np.testing.assert_array_equal(demodulate(modulate(labels.ravel(), mode), mode), labels.ravel())
            self.assertAlmostEqual(float(np.mean(abs(points)**2)), 1)

    def test_gray_neighbors(self):
        points, labels = constellation('16-QAM')
        for i, p in enumerate(points):
            for j, q in enumerate(points):
                if np.isclose(abs(p-q), 2/np.sqrt(10)):
                    self.assertEqual(int(np.sum(labels[i] != labels[j])), 1)

    def test_qpsk_awgn_matches_theory(self):
        for snr in (0, 4, 8):
            m = simulate(Config(channel='awgn', equalizer='perfect', snr_db=snr, symbols=4000), False)['metrics']
            expected = .5*math.erfc(math.sqrt(10**(snr/10)/2))
            sigma = math.sqrt(expected*(1-expected)/m['bits'])
            self.assertLess(abs(m['ber']-expected), 5*sigma)

    def test_clean_multipath_recovery(self):
        for mode in ('QPSK', '16-QAM'):
            m = simulate(Config(modulation=mode, snr_db=40), False)['metrics']
            self.assertEqual(m['errors'], 0)
            self.assertTrue(m['cp_sufficient'])

    def test_insufficient_prefix_and_no_equalizer_degrade_link(self):
        good = simulate(Config(snr_db=40), False)['metrics']
        short = simulate(Config(snr_db=40, cp=0), False)['metrics']
        unequalized = simulate(Config(snr_db=40, equalizer='none'), False)['metrics']
        self.assertFalse(short['cp_sufficient'])
        self.assertGreater(short['evm_percent'], good['evm_percent']*10)
        self.assertGreater(unequalized['ber'], .1)

    def test_reproducibility_and_zero_error_bound(self):
        a = simulate(Config(), False)
        self.assertEqual(a, simulate(Config(), False))
        m = simulate(Config(channel='awgn', snr_db=40), False)['metrics']
        self.assertEqual(m['errors'], 0)
        self.assertGreater(m['ber_ci95'][1], 0)

    def test_channel_is_independent_of_payload_size_and_modulation(self):
        a = simulate(Config(symbols=100))['plots']
        b = simulate(Config(symbols=400, modulation='16-QAM'))['plots']
        self.assertEqual(a['true_channel_db'], b['true_channel_db'])
        self.assertEqual(a['taps'], b['taps'])

    def test_invalid_config(self):
        for kwargs in ({'symbols': 100000}, {'snr_db': float('nan')}, {'cp': 64}, {'channel': 'bogus'}, {'seed': -1}):
            with self.assertRaises(ValueError): simulate(Config(**kwargs))

if __name__ == '__main__': unittest.main()
