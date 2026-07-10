import { useState } from "react";
import InteractionForm from "./InteractionForm";
import ChatInterface from "./ChatInterface";

export default function LogInteractionScreen() {
  const [mode, setMode] = useState("form");

  const tabStyle = (active) => ({
    padding: "10px 20px",
    border: "none",
    borderBottom: active ? "3px solid #4f46e5" : "3px solid transparent",
    background: "transparent",
    fontWeight: 600,
    fontSize: 15,
    color: active ? "#4f46e5" : "#888",
    cursor: "pointer",
  });

  return (
    <div style={{ background: "#fff", borderRadius: 12, boxShadow: "0 1px 4px rgba(0,0,0,0.08)" }}>
      <div style={{ display: "flex", borderBottom: "1px solid #eee", padding: "0 16px" }}>
        <button style={tabStyle(mode === "form")} onClick={() => setMode("form")}>
          📋 Structured Form
        </button>
        <button style={tabStyle(mode === "chat")} onClick={() => setMode("chat")}>
          💬 Chat Mode
        </button>
      </div>
      <div style={{ padding: 24 }}>
        {mode === "form" ? <InteractionForm /> : <ChatInterface />}
      </div>
    </div>
  );
}