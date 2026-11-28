// Supabase Edge Function "fit-ki": Claude schätzt Nährwerte (auch aus Fotos, nur Premium) und wertet den Ess-Tag aus.
// Einrichtung: Dashboard → Edge Functions → Deploy a new function → "Via Editor",
// Name: fit-ki, diesen Text einfügen, "Verify JWT" AUSschalten (die Funktion prüft die Anmeldung selbst).
// Danach unter Edge Functions → Secrets: ANTHROPIC_API_KEY = dein Schlüssel von console.anthropic.com
// Optional: FIT_KI_LIMIT (Aufrufe pro Person und Tag, Standard 40),
//           FIT_KI_MODELL_SCHNELL (Standard claude-haiku-5-5), FIT_KI_MODELL (Standard claude-sonnet-5-5)
import { createClient } from 'jsr:@supabase/supabase-js@2';

const ORIGINS = ['https://fit-waage.github.io', 'https://familienplaner.github.io'];
const LIMIT = Number(Deno.env.get('FIT_KI_LIMIT') ?? '40');
const MODEL_QUICK = Deno.env.get('FIT_KI_MODELL_SCHNELL') ?? 'claude-haiku-5-5';
const MODEL = Deno.env.get('FIT_KI_MODELL') ?? 'claude-sonnet-5-5';

Deno.serve(async (req) => {
  const origin = req.headers.get('origin') ?? '';
  const cors = {
    'Access-Control-Allow-Origin': ORIGINS.includes(origin) ? origin : ORIGINS[0],
    'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Vary': 'Origin',
  };
  const json = (body: unknown, status = 200) =>
    new Response(JSON.stringify(body), { status, headers: { ...cors, 'Content-Type': 'application/json' } });
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  if (req.method !== 'POST') return json({ error: 'method' }, 405);

  try {
    const admin = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!);
    const token = (req.headers.get('authorization') ?? '').replace(/^Bearer\s+/i, '');
    const { data: { user }, error } = await admin.auth.getUser(token);
    if (error || !user) return json({ error: 'not_signed_in' }, 401);

    const body = await req.json().catch(() => ({}));
    const key = Deno.env.get('ANTHROPIC_API_KEY');
    const premium = async () => { const { data } = await admin.rpc('fit_ist_premium', { p_user: user.id }); return !!data; };
    if (body.ping) return json({ ok: !!key, premium: await premium() });
    if (!key) return json({ error: 'not_configured' }, 503);

    const prompt = String(body.prompt ?? '').slice(0, 20000);
    if (!prompt) return json({ error: 'empty' }, 400);
    const img = body.image && typeof body.image.data === 'string' ? body.image : null;
    if (img) {
      if (!(await premium())) return json({ error: 'premium_required' }, 402);
      if (!['image/jpeg', 'image/png', 'image/webp'].includes(img.media_type) || img.data.length > 3_000_000) return json({ error: 'image_invalid' }, 400);
    }

    const { data: count, error: e2 } = await admin.rpc('fit_ki_zaehlen', { p_user: user.id });
    if (e2) return json({ error: 'count_failed' }, 500);
    if (Number(count) > LIMIT) return json({ error: 'rate_limited' }, 429);

    const quick = body.tier === 'quick';
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'x-api-key': key, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
      body: JSON.stringify({
        model: quick ? MODEL_QUICK : MODEL,
        max_tokens: quick ? 1200 : 2000,
        system: 'Du antwortest auf Deutsch. Wenn JSON verlangt ist, antworte nur mit gültigem JSON ohne weiteren Text.',
        messages: [{ role: 'user', content: img
          ? [{ type: 'image', source: { type: 'base64', media_type: img.media_type, data: img.data } }, { type: 'text', text: prompt }]
          : prompt }],
      }),
    });
    if (r.status === 429 || r.status === 529) return json({ error: 'rate_limited' }, 429);
    if (!r.ok) return json({ error: 'upstream', status: r.status }, 502);
    const out = await r.json();
    const text = (out.content ?? []).filter((c: { type: string }) => c.type === 'text').map((c: { text: string }) => c.text).join('');
    return json({ text });
  } catch (_e) {
    return json({ error: 'server' }, 500);
  }
});
