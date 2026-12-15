
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# Create a circuit with 2 qubits and 2 classical bits
circuit = QuantumCircuit(2, 2)

# Create superposition
circuit.h(0)

# Create entanglement
circuit.cx(0, 1)

# Measure both qubits
circuit.measure([0, 1], [0, 1])

# Create a quantum simulator
simulator = AerSimulator()

# Execute the circuit 1024 times
job = simulator.run(circuit, shots=1024)

# Retrieve the measurement results
result = job.result()
counts = result.get_counts()

# Display the quantum circuit and results
print("\nQuantumServe - Quantum Circuit Test")
print("-----------------------------------")

print("\nQuantum Circuit:")
print(circuit.draw(output="text"))

print("\nMeasurement Results:")
print(counts)

print("\nQuantum simulator is working successfully!")
