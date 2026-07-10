import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import client from "../api/client";

export const sendChatMessage = createAsyncThunk(
  "chat/send",
  async (message) => {
    const res = await client.post("/agent/chat", { message });
    return { userMessage: message, agentResponse: res.data };
  }
);

const chatSlice = createSlice({
  name: "chat",
  initialState: { messages: [], status: "idle" },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.status = "loading";
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.messages.push({ role: "user", text: action.payload.userMessage });
        state.messages.push({ role: "agent", text: action.payload.agentResponse.message, meta: action.payload.agentResponse });
        state.status = "idle";
      });
  },
});

export default chatSlice.reducer;

extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.status = "loading";
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.messages.push({ role: "user", text: action.payload.userMessage });
        state.messages.push({ role: "agent", text: action.payload.agentResponse.message, meta: action.payload.agentResponse });
        state.status = "idle";
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.messages.push({ role: "agent", text: "⚠️ Error: " + action.error.message });
        state.status = "idle";
      });
  }