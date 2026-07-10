import { useEffect } from "react";
import { useDispatch } from "react-redux";
import { fetchInteractions } from "./features/interactionsSlice";
import LogInteractionScreen from "./components/LogInteractionScreen";

function App() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  return (
    <div style={{ maxWidth: 800, margin: "40px auto", padding: "0 20px" }}>
      <h1 style={{ fontWeight: 700, fontSize: 28, marginBottom: 4 }}>
        MedIntel AI — HCP Interaction Log
      </h1>
      <p style={{ color: "#666", marginBottom: 24 }}>
        Log your HCP visits via form or natural conversation.
      </p>
      <LogInteractionScreen />
    </div>
  );
}

export default App;