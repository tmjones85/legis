import { fetchCoverage } from '../../lib/api';

export default async function CoveragePage() {
  const data = await fetchCoverage();
  return (
    <main>
      <h2>Source coverage</h2>
      <table style={{ borderCollapse: 'collapse', width: '100%' }}>
        <thead>
          <tr>
            <th>Source</th><th>Type</th><th>Jurisdiction</th><th>Status</th><th>Notes</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((row: any, idx: number) => (
            <tr key={idx}>
              <td>{row.source_name}</td>
              <td>{row.source_type}</td>
              <td>{row.jurisdiction_name}</td>
              <td>{row.support_status}</td>
              <td>{row.notes}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
