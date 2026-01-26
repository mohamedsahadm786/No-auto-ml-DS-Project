import { create } from "zustand";

export const useStore = create((set) => ({
  file: null,
  columns: [],
  form: {
    targetCol: "",
    problemType: "",
    objective: "",
    costFn: "",
    costFp: "",
    ignoreCols: [],
    timeCol: [],
  },
  results: null,

  setFile: (file) => set({ file }),
  setColumns: (columns) => set({ columns }),
  setForm: (updates) =>
    set((state) => ({
      form: { ...state.form, ...updates },
    })),
  setResults: (results) => set({ results }),
}));
