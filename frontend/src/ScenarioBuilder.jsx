
import { useState } from "react";
import {
  Plus, Minus, CheckCircle2,
  RotateCcw, HandHeart, Users
} from "lucide-react";

export default function ScenarioBuilder({
  scenario,
  defaultScenario,
  onApply
}) {
  const [draft, setDraft] = useState(
    () => structuredClone(scenario)
  );

  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  function numberValue(value) {
    return value === "" ? "" : Number(value);
  }

  function updateEntity(group, index, field, value) {
    setDraft((previous) => ({
      ...previous,
      [group]: previous[group].map((item, i) =>
        i === index
          ? { ...item, [field]: value }
          : item
      )
    }));
  }

  function updateMatrix(name, i, j, value) {
    setDraft((previous) => ({
      ...previous,
      [name]: previous[name].map((row, r) =>
        row.map((cell, c) =>
          r === i && c === j
            ? numberValue(value)
            : cell
        )
      )
    }));
  }

  function resize(group, change) {
    setDraft((previous) => {
      const next = structuredClone(previous);
      const items = next[group];

      if (
        (change === 1 && items.length >= 3) ||
        (change === -1 && items.length <= 1)
      ) {
        return previous;
      }

      if (change === 1) {
        const prefix = group === "donors" ? "D" : "R";

        let number = 1;

        while (items.some(item => item.id === `${prefix}${number}`)) {
          number++;
        }

        if (group === "donors") {
          items.push({
            id: `${prefix}${number}`,
            name: `New Donor ${number}`,
            food_type: "Vegetarian meals",
            meals: 20,
            pickup_deadline_minutes: 90
          });
        } else {
          items.push({
            id: `${prefix}${number}`,
            name: `New Recipient ${number}`,
            demand: 40
          });
        }
      } else {
        items.pop();
      }

      for (const name of [
        "distance_matrix_km",
        "travel_time_matrix_minutes"
      ]) {
        const fallback =
          name === "distance_matrix_km" ? 5 : 20;

        next[name] = next.donors.map((_, i) =>
          next.recipients.map((_, j) =>
            previous[name][i]?.[j] ?? fallback
          )
        );
      }

      return next;
    });
  }

  async function submitScenario(event) {
    event.preventDefault();
    setSaving(true);
    setError("");

    try {
      await onApply(draft);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  const supply = draft.donors.reduce(
    (total, donor) => total + Number(donor.meals), 0
  );

  const demand = draft.recipients.reduce(
    (total, recipient) => total + Number(recipient.demand), 0
  );

  return (
    <form
      className="scenario-form"
      onSubmit={submitScenario}
    >
      <section className="panel">
        <h2>Create your redistribution scenario</h2>

        <p className="muted">
          Customize food availability, community
          demand and transportation constraints.
        </p>

        <label>
          Scenario name
          <input
            required
            value={draft.scenario_name}
            onChange={(e) => setDraft({
              ...draft,
              scenario_name: e.target.value
            })}
          />
        </label>

        <div className="scenario-summary">
          <div>
            <small>Available meals</small>
            <strong>{supply}</strong>
          </div>

          <div>
            <small>Required meals</small>
            <strong>{demand}</strong>
          </div>

          <div>
            <small>Food shortage</small>
            <strong>{Math.max(0, demand - supply)}</strong>
          </div>

          <div>
            <small>Required qubits</small>
            <strong>
              {draft.donors.length * draft.recipients.length}
            </strong>
          </div>
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h2><HandHeart size={22} /> Food donors</h2>

          <div className="editor-actions">
            <button type="button" className="secondary"
              disabled={draft.donors.length >= 3 || saving}
              onClick={() => resize("donors", 1)}>
              <Plus size={16} /> Add
            </button>

            <button type="button" className="secondary"
              disabled={draft.donors.length <= 1 || saving}
              onClick={() => resize("donors", -1)}>
              <Minus size={16} /> Remove last
            </button>
          </div>
        </div>

        <div className="entity-grid">
          {draft.donors.map((donor, i) => (
            <div className="editor-card" key={donor.id}>
              <span className="tag">{donor.id}</span>

              <label>
                Donor name
                <input required value={donor.name}
                  onChange={(e) => updateEntity(
                    "donors", i, "name", e.target.value
                  )} />
              </label>

              <label>
                Food type
                <input required value={donor.food_type}
                  onChange={(e) => updateEntity(
                    "donors", i, "food_type", e.target.value
                  )} />
              </label>

              <label>
                Available meals
                <input type="number" required
                  min="1" max="10000" step="1"
                  value={donor.meals}
                  onChange={(e) => updateEntity(
                    "donors", i, "meals",
                    numberValue(e.target.value)
                  )} />
              </label>

              <label>
                Time limit (minutes)
                <input type="number" required
                  min="1" max="10000" step="1"
                  value={donor.pickup_deadline_minutes}
                  onChange={(e) => updateEntity(
                    "donors", i,
                    "pickup_deadline_minutes",
                    numberValue(e.target.value)
                  )} />
              </label>
            </div>
          ))}
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h2><Users size={22} /> Recipients</h2>

          <div className="editor-actions">
            <button type="button" className="secondary"
              disabled={draft.recipients.length >= 3 || saving}
              onClick={() => resize("recipients", 1)}>
              <Plus size={16} /> Add
            </button>

            <button type="button" className="secondary"
              disabled={draft.recipients.length <= 1 || saving}
              onClick={() => resize("recipients", -1)}>
              <Minus size={16} /> Remove last
            </button>
          </div>
        </div>

        <div className="entity-grid">
          {draft.recipients.map((recipient, i) => (
            <div className="editor-card" key={recipient.id}>
              <span className="tag">{recipient.id}</span>

              <label>
                Organization name
                <input required value={recipient.name}
                  onChange={(e) => updateEntity(
                    "recipients", i, "name",
                    e.target.value
                  )} />
              </label>

              <label>
                Required meals
                <input type="number" required
                  min="1" max="10000" step="1"
                  value={recipient.demand}
                  onChange={(e) => updateEntity(
                    "recipients", i, "demand",
                    numberValue(e.target.value)
                  )} />
              </label>
            </div>
          ))}
        </div>
      </section>

      {[
        ["distance_matrix_km", "Transportation distances (km)"],
        ["travel_time_matrix_minutes", "Travel times (minutes)"]
      ].map(([name, title]) => (
        <section className="panel" key={name}>
          <h2>{title}</h2>

          <p className="muted">
            Enter a value for every donor-recipient connection.
          </p>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Donor</th>
                  {draft.recipients.map(recipient => (
                    <th key={recipient.id}>
                      {recipient.name}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {draft.donors.map((donor, i) => (
                  <tr key={donor.id}>
                    <td>{donor.name}</td>

                    {draft[name][i].map((value, j) => (
                      <td key={j}>
                        <input
                          type="number"
                          className="matrix-input"
                          required
                          min="0"
                          max="10000"
                          step="1"
                          value={value}
                          aria-label={
                            `${title}: ${donor.name} to ${draft.recipients[j].name}`
                          }
                          onChange={(e) => updateMatrix(
                            name, i, j, e.target.value
                          )}
                        />
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      ))}

      <section className="panel">
        <h2>Validate your scenario</h2>

        <p className="muted">
          Maximum three donors and three recipients.
          Each food batch is allocated to at most one recipient.
          Some capacity combinations may require an extended
          QUBO formulation and are not supported.
        </p>

        {error && (
          <div className="error-message" role="alert">
            {error}
          </div>
        )}

        <div className="editor-actions">
          <button type="submit" className="primary"
            disabled={saving}>
            <CheckCircle2 size={18} />
            {saving
              ? "Validating..."
              : "Validate and use scenario"}
          </button>

          <button type="button" className="secondary"
            disabled={saving}
            onClick={() => {
              setDraft(structuredClone(defaultScenario));
              setError("");
            }}>
            <RotateCcw size={16} />
            Restore sample data
          </button>
        </div>
      </section>
    </form>
  );
}
