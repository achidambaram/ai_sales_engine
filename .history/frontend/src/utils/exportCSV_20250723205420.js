// src/utils/exportCSV.js
import { saveAs } from 'file-saver';
import Papa from 'papaparse';

export const exportToCSV = (leads) => {
  const csv = Papa.unparse(leads);
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  saveAs(blob, 'leads.csv');
};
