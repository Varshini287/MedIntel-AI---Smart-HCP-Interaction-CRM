import { useState } from "react";
import { useDispatch } from "react-redux";
import { createInteraction } from "../features/interactionsSlice";

export default function InteractionForm() {
  const dispatch = useDispatch();
  const [form, setForm] = useState({
    hcp_name: "",
    topic: "",
    summary: "",
    sentiment: "neutral",
    samples_given: "",
  });
  const [submitted, setSubmitted] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const payload = {
      ...form,
      samples_given: form.samples_given
        ? form.samples_given.split(",").map((s) => s.trim())
        : [],
      channel: "form",
    };
    await dispatch(createInteraction(payload));
    setSubmitted(true);
    setForm({ hcp_name: "", topic: "", summary: "", sentiment: "neutral", samples_given: "" });
    setTimeout(() => setSubmitted(false), 2500);
  };

  const inputStyle = {
    width: "100%",
    padding: "10px 12px",
    border: "1px solid #ddd",
    borderRadius: 8,
    fontSize: 14,
    fontFamily: "inherit",
    marginTop: 4,
  };
  const labelStyle = { fontSize: 13, fontWeight: 600, color: "#444" };

  return (
    <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div>
        <label style={labelStyle}>HCP Name</label>
        <input style={inputStyle} name="hcp_name" value={form.hcp_name} onChange={handleChange} required placeholder="Dr. Sharma" />
      </div>

      <div>
        <label style={labelStyle}>Topic / Product Discussed</label>
        <input style={inputStyle} name="topic" value={form.topic} onChange={handleChange} required placeholder="CardioX" />
      </div>

      <div>
        <label style={labelStyle}>Summary</label>
        <textarea style={{ ...inputStyle, minHeight: 80 }} name="summary" value={form.summary} onChange={handleChange} required placeholder="Discussed new cardio drug, positive response..." />
      </div>

      <div>
        <label style={labelStyle}>Sentiment</label>
        <select style={inputStyle} name="sentiment" value={form.sentiment} onChange={handleChange}>
          <option value="positive">Positive</option>
          <option value="neutral">Neutral</option>
          <option value="negative">Negative</option>
        </select>
      </div>

      <div>
        <label style={labelStyle}>Samples Given (comma separated)</label>
        <input style={inputStyle} name="samples_given" value={form.samples_given} onChange={handleChange} placeholder="CardioX 10mg, Brochure" />
      </div>

      <button
        type="submit"
        style={{
          padding: "12px",
          background: "#4f46e5",
          color: "#fff",
          border: "none",
          borderRadius: 8,
          fontWeight: 600,
          fontSize: 15,
          cursor: "pointer",
        }}
      >
        Log Interaction
      </button>

      {submitted && <p style={{ color: "#16a34a", fontWeight: 600, textAlign: "center" }}>✅ Interaction logged successfully!</p>}
    </form>
  );
}