"""Tile map generation from RNG output (quantum or classical)."""
import numpy as np
from quantum_rng import generate as _quantum_gen
from classical_rng import generate as _classical_gen

# tile types: water=0, sand=1, grass=2, forest=3, mountain=4
_THRESHOLDS = [0.3, 0.45, 0.65, 0.8]


def _to_tiles(floats: np.ndarray) -> np.ndarray:
    tiles = np.zeros(floats.shape, dtype=np.int32)
    for i, t in enumerate(_THRESHOLDS):
        tiles[floats >= t] = i + 1
    return tiles


def from_quantum(width: int, height: int) -> np.ndarray:
    floats = _quantum_gen(width * height).reshape(height, width)
    return _to_tiles(floats)


def from_classical(width: int, height: int, seed: int) -> np.ndarray:
    floats = _classical_gen(width, height, seed)
    return _to_tiles(floats)
