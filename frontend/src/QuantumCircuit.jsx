
import { useState } from "react";
import { Cpu, Download, Eye, CheckCircle2 } from "lucide-react";

import {
  ResponsiveContainer, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip
} from "recharts";

const API = "http://127.0.0.1:5000/api";

export function downloadFile(filename, content, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");

  link.href = url;
  link.download = filename;

  document.body.appendChild(link);
  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export default function QuantumCircuit({
  experimentId,
  quantum
}) {
  const [circuit, setCircuit] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadCircuit() {
    if (!experimentId) {
      setError("No saved experiment selected.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API}/history/${experimentId}/circuit`
      );

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(
          data.error || "Unable to load circuit."
        );
      }

      setCircuit(data.circuit);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  }

  const gateData = circuit
    ? Object.entries(circuit.gate_counts).map(
        ([gate, count]) => ({
          gate: gate.toUpperCase(),
          count
        })
      )
    : [];

  const probabilityData = Object.entries(
    quantum?.measurement_counts ?? {}
  )
    .sort((a, b) => b[1] - a[1])
    .slice(0, 10)
    .map(([state, count]) => ({
      state,
      probability: Number(
        ((count / quantum.shots) * 100).toFixed(2)
      )
    }));

  return (
    <>
      <section className="panel">

        <div className="section-heading">
          <h2>
            <Cpu size={22} />
            Optimized quantum circuit
          </h2>

          <span className="tag">
            Experiment #{experimentId ?? "—"}
          </span>
        </div>

        <p className="muted">
          Reconstruct the actual QAOA circuit using the
          optimized parameters stored with this experiment.
        </p>

        <div className="editor-actions">

          <button
            className="primary"
            disabled={loading || !experimentId}
            onClick={loadCircuit}
          >
            <Eye size={17} />

            {loading
              ? "Loading circuit..."
              : "View quantum circuit"}
          </button>

          {circuit && (
            <button
              className="secondary"
              onClick={() => downloadFile(
                `QuantumServe_Circuit_${experimentId}.txt`,
                circuit.circuit_text,
                "text/plain;charset=utf-8"
              )}
            >
              <Download size={17} />
              Download circuit
            </button>
          )}

        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {circuit && (
          <>
            <div className="success-message">
              <CheckCircle2 size={19} />
              Actual optimized circuit reconstructed
              successfully using Qiskit.
            </div>

            <div className="scenario-summary">

              <div>
                <small>Qubits</small>
                <strong>{circuit.num_qubits}</strong>
              </div>

              <div>
                <small>QAOA layers</small>
                <strong>{circuit.layers}</strong>
              </div>

              <div>
                <small>Circuit depth</small>
                <strong>{circuit.depth}</strong>
              </div>

              <div>
                <small>Quantum gates</small>
                <strong>{circuit.total_gates}</strong>
              </div>

            </div>

            <h3>Quantum circuit diagram</h3>

            <pre
              style={{
                background: "#153e2f",
                color: "#e4efdc",
                padding: "24px",
                borderRadius: "12px",
                overflow: "auto",
                maxHeight: "650px",
                fontFamily: "Consolas, monospace",
                fontSize: "12px",
                lineHeight: 1.35,
                whiteSpace: "pre"
              }}
            >
              {circuit.circuit_text}
            </pre>

            <p className="muted">
              Circuit shown before measurement.
              Scroll to inspect the complete diagram.
            </p>

            <h3>Optimized rotation parameters</h3>

            <div className="table-wrap">
              <table>

                <thead>
                  <tr>
                    <th>Layer</th>
                    <th>Gamma (γ)</th>
                    <th>Beta (β)</th>
                  </tr>
                </thead>

                <tbody>
                  {circuit.gammas.map((gamma, i) => (
                    <tr key={i}>
                      <td>{i + 1}</td>
                      <td>{gamma.toFixed(6)}</td>
                      <td>{circuit.betas[i].toFixed(6)}</td>
                    </tr>
                  ))}
                </tbody>

              </table>
            </div>

            <h3>Quantum gate distribution</h3>

            <div className="chart">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={gateData}>

                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="gate" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />

                  <Bar
                    dataKey="count"
                    fill="#36785b"
                    radius={[8, 8, 0, 0]}
                  />

                </BarChart>
              </ResponsiveContainer>
            </div>
          </>
        )}

      </section>

      <section className="panel">

        <h2>Quantum measurement probabilities</h2>

        <p className="muted">
          Ten most frequently sampled quantum states.
          Probabilities are calculated from actual measurements.
        </p>

        {probabilityData.length > 0 ? (
          <div
            className="chart large-chart"
            style={{ overflowX: "auto" }}
          >
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={probabilityData}
                margin={{ bottom: 40 }}
              >

                <CartesianGrid strokeDasharray="3 3" />

                <XAxis
                  dataKey="state"
                  angle={-35}
                  textAnchor="end"
                  interval={0}
                  height={70}
                />

                <YAxis unit="%" />

                <Tooltip
                  formatter={(value) => [
                    `${value}%`,
                    "Sample probability"
                  ]}
                />

                <Bar
                  dataKey="probability"
                  fill="#36785b"
                  radius={[6, 6, 0, 0]}
                />

              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="muted">
            No quantum measurement data available.
          </p>
        )}

        <p className="muted">
          The most frequently measured state is not
          necessarily the optimal valid allocation.
        </p>

      </section>
    </>
  );
}
