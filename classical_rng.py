"""Classical Perlin noise random number generator using opensimplex."""
import numpy as np
from opensimplex import OpenSimplex


def generate(width: int, height: int, seed: int) -> np.ndarray:
    gen = OpenSimplex(seed)
    scale = 0.05
    xs = np.arange(width) * scale
    ys = np.arange(height) * scale
    grid = np.array([[gen.noise2(x, y) for x in xs] for y in ys])
    return (grid + 1) / 2
