"""Quantum random number generator using Qiskit AER simulator."""
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

_N_QUBITS = 16
_simulator = AerSimulator()


def generate(n: int) -> np.ndarray:
    qc = QuantumCircuit(_N_QUBITS)
    qc.h(range(_N_QUBITS))
    qc.measure_all()
    result = _simulator.run(qc, shots=n, memory=True).result()
    memory = result.get_memory(0)
    values = np.array([int(bits, 2) for bits in memory], dtype=np.float64)
    return values / (2 ** _N_QUBITS)
