// Shared contact details used across every piece (fax, direct lines, event contact, page links).
// GET /api/settings  -> everyone can read
// PUT /api/settings  -> save (body: settings JSON), needs the same EDIT_PASSCODE as locations
// A field saved as "" removes that line from the materials; a missing field uses the built-in default.
import { getStore } from '@netlify/blobs';

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

const FIELDS = ['fax', 'direct', 'liaison', 'eventsEmail', 'eventsPhone', 'linkConsult', 'linkFind', 'linkTameHand', 'linkTameBack',
  'piName', 'piPhone', 'piEmail', 'wcName', 'wcPhone', 'wcEmail', 'chName', 'chPhone', 'chEmail', 'amerixHide'];

export default async (req) => {
  const store = getStore({ name: 'settings', consistency: 'strong' });
  if (req.method === 'GET') return json((await store.get('contacts', { type: 'json' })) || {});

  const expected = process.env.EDIT_PASSCODE;
  if (!expected) return json({ error: 'Editing is not set up yet. Add an EDIT_PASSCODE environment variable in Netlify and redeploy.' }, 503);
  if (req.headers.get('x-edit-passcode') !== expected) return json({ error: 'Wrong passcode.' }, 401);

  if (req.method === 'PUT') {
    let body;
    try { body = await req.json(); } catch { return json({ error: 'Invalid data.' }, 400); }
    const out = {};
    for (const k of FIELDS) if (typeof (body || {})[k] === 'string') out[k] = body[k].slice(0, k.endsWith('Hide') ? 8000 : 200);
    out.updatedAt = new Date().toISOString();
    await store.setJSON('contacts', out);
    return json(out);
  }
  return json({ error: 'Method not allowed.' }, 405);
};

export const config = { path: '/api/settings' };
