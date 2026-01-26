import Papa from "papaparse";
import * as XLSX from "xlsx";

export const extractColumns = (file) => {
  return new Promise((resolve, reject) => {
    if (file.name.endsWith(".csv")) {
      Papa.parse(file, {
        header: true,
        skipEmptyLines: true,
        complete: (res) => {
          resolve(Object.keys(res.data[0]));
        },
        error: reject,
      });
    } else if (file.name.endsWith(".xlsx")) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const wb = XLSX.read(e.target.result, { type: "binary" });
        const sheet = wb.Sheets[wb.SheetNames[0]];
        const json = XLSX.utils.sheet_to_json(sheet);
        resolve(Object.keys(json[0]));
      };
      reader.readAsBinaryString(file);
    } else {
      reject("Unsupported file format");
    }
  });
};
