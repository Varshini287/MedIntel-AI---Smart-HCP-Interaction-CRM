import { configureStore } from "@reduxjs/toolkit";
import interactionsReducer from "../features/interactionsSlice";
import chatReducer from "../features/chatSlice";

export const store = configureStore({
  reducer: {
    interactions: interactionsReducer,
    chat: chatReducer,
  },
});