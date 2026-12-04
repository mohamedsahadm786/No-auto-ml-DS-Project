import Papa from "papaparse";
import * as XLSX from "xlsx";

// Columns, plus the distinct values of every column that has only a few
// (used to offer the positive class for a binary target).
const summarize = (rows) => {
  const columns = rows.length ? Object.keys(rows[0]) : [];
  const valueCounts = {};
  for (const col of columns) {
    const counts = new Map();
    for (const row of rows) {
      const v = row[col];
      if (v === undefined || v === null || v === "") continue;
      const key = String(v);
      counts.set(key, (counts.get(key) || 0) + 1);
      if (counts.size > 20) break;
    }
    if (counts.size <= 20) {
      valueCounts[col] = [...counts.entries()].sort((a, b) => b[1] - a[1]);
    }
  }
  return { columns, valueCounts, rowCount: rows.length };
};

export const extractColumns = (file) => {
  return new Promise((resolve, reject) => {
    const name = file.name.toLowerCase();
    if (name.endsWith(".csv")) {
      Papa.parse(file, {
        header: true,
        skipEmptyLines: true,
        // A blank header (e.g. a saved pandas index) gets the name pandas gives it on the server
        transformHeader: (h, i) => (h.trim() === "" ? `Unnamed: ${i}` : h),
        complete: (res) => {
          if (!res.data.length) return reject(new Error("The file has no rows"));
          resolve(summarize(res.data));
        },
        error: reject,
      });
    } else if (name.endsWith(".xlsx")) {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const wb = XLSX.read(e.target.result, { type: "array" });
          const sheet = wb.Sheets[wb.SheetNames[0]];
          const json = XLSX.utils.sheet_to_json(sheet);
          if (!json.length) return reject(new Error("The sheet has no rows"));
          resolve(summarize(json));
        } catch (err) {
          reject(err);
        }
      };
      reader.onerror = reject;
      reader.readAsArrayBuffer(file);
    } else {
      reject(new Error("Unsupported file format (use .csv or .xlsx)"));
    }
  });
};
