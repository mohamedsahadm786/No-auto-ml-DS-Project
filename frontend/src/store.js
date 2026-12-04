import { create } from "zustand";

const emptyForm = {
  targetCol: "",
  problemType: "",
  objective: "",
  costFn: "",
  costFp: "",
  positiveClass: "",
  ignoreCols: [],
  timeCol: [],
};

export const useStore = create((set) => ({
  file: null,
  columns: [],
  valueCounts: {},
  rowCount: 0,
  form: { ...emptyForm },
  results: null,

  setFile: (file) => set({ file }),
  setColumns: (columns) => set({ columns }),
  setDataset: ({ columns, valueCounts, rowCount }) =>
    set({ columns, valueCounts, rowCount, form: { ...emptyForm } }),
  setForm: (updates) =>
    set((state) => ({
      form: { ...state.form, ...updates },
    })),
  setResults: (results) => set({ results }),
}));
