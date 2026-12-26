"""Remove the faint hiss of the narrator's voice.

The voice model copies the sound of the room from the recording that it follows, but only while it
speaks. In earphones this hiss is heard as a noise that comes and goes with every phrase, and the next
phrase seems to begin too late. DeepFilterNet 3 (Hendrik Schroeter, MIT or Apache-2.0) removes it. The
network is an ONNX file; the signal processing around it follows its model card
(huggingface.co/soniqo/DeepFilterNet3-ONNX).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

FFT, HOP, BINS, BANDS, LOW = 960, 480, 481, 32, 96       # at 48 kHz; the LOW lowest bins get a filter, the others a gain
ALPHA = 0.99                                             # running mean of the levels, about 1 s


class Denoiser:
    def __init__(self, folder: Path, threads: int = 0):
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.intra_op_num_threads = threads
        self.net = ort.InferenceSession(str(Path(folder) / "deepfilter.onnx"), o, providers=["CPUExecutionProvider"])
        x = np.fromfile(Path(folder) / "deepfilter-auxiliary.bin", "<f4")
        self.to_bands, self.to_bins = x[:BINS * BANDS].reshape(BINS, BANDS), x[BINS * BANDS:-FFT].reshape(BANDS, BINS)
        self.window = x[-FFT:]

    @staticmethod
    def _mean(x: np.ndarray, first: np.ndarray) -> np.ndarray:
        from scipy.signal import lfilter
        return lfilter([1 - ALPHA], [1, -ALPHA], x, axis=0, zi=(ALPHA * first)[None])[0]

    def __call__(self, a: np.ndarray) -> np.ndarray:
        """24 kHz in, 24 kHz out, same length."""
        from scipy.signal import resample_poly
        if not len(a):
            return a
        x = resample_poly(a, 2, 1)
        n = len(x)
        x = np.concatenate([np.zeros(HOP), x, np.zeros(FFT + -n % HOP)]).astype(np.float32)
        spec = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, FFT)[::HOP] * self.window, axis=1) / FFT
        bands = 10 * np.log10(np.abs(spec) ** 2 @ self.to_bands + 1e-10)
        bands = (bands - self._mean(bands, np.linspace(-60, -90, BANDS))) / 40
        low = spec[:, :LOW]
        unit = low / np.sqrt(self._mean(np.abs(low), np.linspace(1e-3, 1e-4, LOW)))
        gain, taps = self.net.run(["erb_mask", "df_coefs"], {
            "feat_erb": bands[None, None].astype(np.float32),
            "feat_spec": np.stack([unit.real, unit.imag])[None].astype(np.float32)})
        spec = spec * (gain[0, 0] @ self.to_bins)
        taps, near = taps[0, ..., 0] + 1j * taps[0, ..., 1], np.pad(low, ((2, 2), (0, 0)))
        spec[:, :LOW] = sum(taps[i] * near[i:i + len(low)] for i in range(5))
        y = np.fft.irfft(spec * FFT, FFT, axis=1) * self.window
        out = np.zeros(len(x) + FFT)
        for k in (0, 1):                                 # the windows overlap by one half
            z = y[k::2].reshape(-1)
            out[k * HOP:k * HOP + len(z)] += z
        return resample_poly(out[HOP:HOP + n], 1, 2).astype(np.float32)[:len(a)]
