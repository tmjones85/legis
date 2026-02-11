const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';

export async function fetchSearch(params: URLSearchParams) {
  const res = await fetch(`${API_BASE}/api/search?${params.toString()}`, { cache: 'no-store' });
  if (!res.ok) throw new Error('search failed');
  return res.json();
}

export async function fetchCoverage() {
  const res = await fetch(`${API_BASE}/api/coverage`, { cache: 'no-store' });
  if (!res.ok) throw new Error('coverage failed');
  return res.json();
}

export async function fetchItem(id: string) {
  const res = await fetch(`${API_BASE}/api/items/${id}`, { cache: 'no-store' });
  if (!res.ok) throw new Error('item failed');
  return res.json();
}
