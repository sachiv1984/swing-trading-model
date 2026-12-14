import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';
import { clearLegacyStorage } from './lib/legacyStorage';
import reportWebVitals from './lib/reportWebVitals';

// ST-17 (BLG-FE-319, v9.19): the legacy placeholder keys are no longer
// written; remove any left from earlier versions (one release only).
clearLegacyStorage();

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

// ST-06 (BLG-QA-271, v9.18): Core Web Vitals (performance_budget.md §4.3).
reportWebVitals();
