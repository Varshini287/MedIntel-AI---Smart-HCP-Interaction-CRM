import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import client from "../api/client";

export const fetchInteractions = createAsyncThunk(
  "interactions/fetch",
  async () => {
    const res = await client.get("/interactions");
    return res.data;
  }
);

export const createInteraction = createAsyncThunk(
  "interactions/create",
  async (payload) => {
    const res = await client.post("/interactions", payload);
    return res.data;
  }
);

const interactionsSlice = createSlice({
  name: "interactions",
  initialState: { items: [], status: "idle" },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.items = action.payload;
        state.status = "succeeded";
      })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.items.unshift(action.payload);
      });
  },
});

export default interactionsSlice.reducer;