const API_BASE_URL = "http://127.0.0.1:8001"; // use 127.0.0.1 em vez de localhost

export async function translate({ text, glossary, context, source_lang, target_lang }) {
  const res = await fetch(`${API_BASE_URL}/translate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source_lang, target_lang, text, glossary, context }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Erro ao traduzir (HTTP ${res.status}).`);
  }

  return res.json();
}


export function parseGlossary(lines) {
  // formato: termo=traducao (1 por linha)
  const out = {};
  const raw = (lines || "").split("\n");
  for (const line of raw) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    const idx = trimmed.indexOf("=");
    if (idx <= 0) continue;
    const k = trimmed.slice(0, idx).trim();
    const v = trimmed.slice(idx + 1).trim();
    if (k && v) out[k] = v;
  }
  return out;
}
