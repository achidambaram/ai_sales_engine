import React, { useState } from 'react';
import axios from 'axios';
import { saveAs } from 'file-saver';
import { exportToCSV } from './utils/exportCSV';
import './App.css';

function App() {
  const [company, setCompany] = useState('');
  const [domain, setDomain] = useState('');
  const [roles, setRoles] = useState('CEO,CTO');
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleScrape = async (e) => {
    e.preventDefault();
    if (!company || !domain || !roles) return alert('Fill all fields.');

    setLoading(true);
    setLeads([]);

    try {
      const res = await axios.post('http://localhost:8000/scrape', {
        company,
        domain,
        roles: roles.split(',').map(r => r.trim())
      });
      setLeads(res.data.leads || []);
    } catch (err) {
      console.error(err);
      alert('Scraping failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <h1>Lead Generator</h1>
      <form onSubmit={handleScrape}>
        <input placeholder="Company" value={company} onChange={(e) => setCompany(e.target.value)} />
        <input placeholder="Domain" value={domain} onChange={(e) => setDomain(e.target.value)} />
        <input placeholder="Roles (comma separated)" value={roles} onChange={(e) => setRoles(e.target.value)} />
        <button type="submit">Find Leads</button>
      </form>

      {loading && <p>⏳ Scraping...</p>}
      {leads.length > 0 && (
        <>
          <button onClick={() => exportToCSV(leads)}>Download CSV</button>
          <table>
            <thead>
              <tr>
                <th>Name</th><th>Headline</th><th>Email</th><th>LinkedIn</th>
              </tr>
            </thead>
            <tbody>
              {leads.map((l, i) => (
                <tr key={i}>
                  <td>{l.name}</td>
                  <td>{l.headline}</td>
                  <td>{l.email}</td>
                  <td><a href={l.linkedin} target="_blank" rel="noreferrer">View</a></td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default App;
