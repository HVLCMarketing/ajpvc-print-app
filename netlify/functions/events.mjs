// Shared event list for the print app (event flyers fill from the selected event).
// GET    /api/events            -> everyone can read the list
// PUT    /api/events            -> save one event (body: event JSON), needs passcode
// DELETE /api/events?id=...     -> delete one event, needs passcode
// Uses the same EDIT_PASSCODE as locations.
import { getStore } from '@netlify/blobs';

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

const FIELDS = ['id', 'eventName', 'date', 'time', 'place', 'address', 'note', 'updatedAt'];

function clean(ev) {
  const out = {};
  for (const k of FIELDS) {
    if (ev[k] === undefined || ev[k] === null) continue;
    out[k] = String(ev[k]).slice(0, 300);
  }
  return out;
}

export default async (req) => {
  const store = getStore({ name: 'events', consistency: 'strong' });
  const url = new URL(req.url);

  if (req.method === 'GET') {
    const { blobs } = await store.list();
    const list = (await Promise.all(blobs.map((b) => store.get(b.key, { type: 'json' })))).filter(Boolean);
    list.sort((a, b) => String(a.eventName || '').localeCompare(String(b.eventName || '')));
    return json(list);
  }

  const expected = process.env.EDIT_PASSCODE;
  if (!expected) return json({ error: 'Editing is not set up yet. Add an EDIT_PASSCODE environment variable in Netlify and redeploy.' }, 503);
  if (req.headers.get('x-edit-passcode') !== expected) return json({ error: 'Wrong passcode.' }, 401);

  if (req.method === 'PUT') {
    let body;
    try { body = await req.json(); } catch { return json({ error: 'Invalid data.' }, 400); }
    const ev = clean(body || {});
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(ev.id || '')) return json({ error: 'Missing or invalid id.' }, 400);
    ev.updatedAt = new Date().toISOString();
    await store.setJSON(ev.id, ev);
    return json(ev);
  }

  if (req.method === 'DELETE') {
    const id = url.searchParams.get('id') || '';
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(id)) return json({ error: 'Invalid id.' }, 400);
    await store.delete(id);
    return new Response(null, { status: 204 });
  }

  return json({ error: 'Method not allowed.' }, 405);
};

export const config = { path: '/api/events' };
