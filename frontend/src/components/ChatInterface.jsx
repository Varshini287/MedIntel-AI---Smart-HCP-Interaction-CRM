import { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { sendChatMessage } from "../features/chatSlice";

export default function ChatInterface() {
  const dispatch = useDispatch();
  const { messages, status } = useSelector((state) => state.chat);
  const [input, setInput] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    dispatch(sendChatMessage(input));
    setInput("");
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", height: 420 }}>
      <div style={{ flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: 10, paddingRight: 4 }}>
        {messages.length === 0 && (
          <p style={{ color: "#999", fontSize: 14, textAlign: "center", marginTop: 40 }}>
            Try: "Met Dr. Sharma today, discussed CardioX, he wants samples next week"
          </p>
        )}
        {messages.map((m, i) => (
          <div
            key={i}
            style={{
              alignSelf: m.role === "user" ? "flex-end" : "flex-start",
              background: m.role === "user" ? "#4f46e5" : "#f1f1f5",
              color: m.role === "user" ? "#fff" : "#222",
              padding: "10px 14px",
              borderRadius: 12,
              maxWidth: "75%",
              fontSize: 14,
              lineHeight: 1.4,
            }}
          >
            {m.text}
            {m.meta?.tool && (
              <div style={{ fontSize: 11, opacity: 0.7, marginTop: 4 }}>
                tool: {m.meta.tool}
              </div>
            )}
          </div>
        ))}
        {status === "loading" && (
          <div style={{ alignSelf: "flex-start", color: "#999", fontSize: 13 }}>Agent is thinking...</div>
        )}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={handleSend} style={{ display: "flex", gap: 8, marginTop: 12 }}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your interaction naturally..."
          style={{
            flex: 1,
            padding: "10px 14px",
            border: "1px solid #ddd",
            borderRadius: 8,
            fontSize: 14,
            fontFamily: "inherit",
          }}
        />
        <button
          type="submit"
          style={{
            padding: "10px 20px",
            background: "#4f46e5",
            color: "#fff",
            border: "none",
            borderRadius: 8,
            fontWeight: 600,
            cursor: "pointer",
          }}
        >
          Send
        </button>
      </form>
    </div>
  );
}