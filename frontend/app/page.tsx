'use client';

import { useState } from 'react';

interface SearchItem {
  id: string;
  title: string;
  jurisdiction_name: string;
  jurisdiction_level: string;
  identifier: string;
  status: string;
  updated_at: string;
  excerpt?: string;
  source_url: string;
}

export default function HomePage() {
  const [q, setQ] = useState('AED');
  const [levels, setLevels] = useState('federal,state,local');
  const [states, setStates] = useState('CA,TX,NY');
  const [locals, setLocals] = useState('nyc,la,chi,mia,sea');
  const [status, setStatus] = useState('');
  const [datePreset, setDatePreset] = useState('30d');
  const [results, setResults] = useState<SearchItem[]>([]);

  async function runSearch(event?: React.FormEvent) {
    event?.preventDefault();
    const params = new URLSearchParams({ q, levels, states, locals, status, date_preset: datePreset, limit: '25', offset: '0' });
    const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000'}/api/search?${params.toString()}`);
    const json = await res.json();
    setResults(json.items || []);
  }

  return (
    <main>
      <form onSubmit={runSearch} style={{ display: 'grid', gap: 8, marginBottom: 20 }}>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder='keywords (e.g., "short-term rental" +AED -hotel)' />
        <input value={levels} onChange={(e) => setLevels(e.target.value)} placeholder="levels: federal,state,local" />
        <input value={states} onChange={(e) => setStates(e.target.value)} placeholder="states: CA,TX,NY" />
        <input value={locals} onChange={(e) => setLocals(e.target.value)} placeholder="locals: nyc,la,chi" />
        <input value={status} onChange={(e) => setStatus(e.target.value)} placeholder="status filter" />
        <select value={datePreset} onChange={(e) => setDatePreset(e.target.value)}>
          <option value="7d">Last 7 days</option>
          <option value="30d">Last 30 days</option>
          <option value="90d">Last 90 days</option>
        </select>
        <button type="submit">Search</button>
      </form>

      <section>
        {results.map((item) => (
          <article key={item.id} style={{ border: '1px solid #ddd', padding: 12, marginBottom: 10 }}>
            <h3><a href={`/items/${item.id}`}>{item.title}</a></h3>
            <div>{item.jurisdiction_name} · {item.identifier} · {item.status} · {new Date(item.updated_at).toLocaleDateString()}</div>
            {item.excerpt && <p>{item.excerpt}</p>}
            <a href={item.source_url} target="_blank">Official source</a>
          </article>
        ))}
      </section>
    </main>
  );
}
