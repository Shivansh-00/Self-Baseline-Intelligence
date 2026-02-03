import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export const createBaseline = async (payload) => {
  const { data } = await api.post("/baseline/create", payload);
  return data;
};

export const analyzeText = async (payload) => {
  const { data } = await api.post("/analyze/text", payload);
  return data;
};

export const getCci = async (userId) => {
  const { data } = await api.get("/metrics/cci", { params: { user_id: userId } });
  return data;
};

export const getDrift = async (userId) => {
  const { data } = await api.get("/metrics/drift", { params: { user_id: userId } });
  return data;
};

export const getExplain = async (userId) => {
  const { data } = await api.get("/explain", { params: { user_id: userId } });
  return data;
};
