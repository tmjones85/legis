import { fetchItem } from '../../../lib/api';

export default async function ItemPage({ params }: { params: { id: string } }) {
  const item = await fetchItem(params.id);
  return (
    <main>
      <h2>{item.title}</h2>
      <p>{item.jurisdiction_name} · {item.identifier} · {item.status}</p>
      <p>{item.summary}</p>
      <p><a href={item.source_url} target="_blank">Official page</a></p>
      {item.full_text_url && <p><a href={item.full_text_url} target="_blank">Full text</a></p>}
      <h3>Actions</h3>
      <ul>
        {item.actions.map((action: any, idx: number) => (
          <li key={idx}>{action.action_date || 'N/A'} - {action.action_text}</li>
        ))}
      </ul>
      <h3>Tags</h3>
      <p>{item.tags.join(', ')}</p>
      <h3>Related keywords</h3>
      <p>{item.related_keywords.join(', ')}</p>
    </main>
  );
}
