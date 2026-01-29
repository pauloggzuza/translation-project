import React, { useMemo, useState } from "react";
import { parseGlossary, translate } from "./api";
import "./styles.css";

export default function App() {
  const [text, setText] = useState("");
  const [glossaryText, setGlossaryText] = useState("Enviar=Submit\nConcluir=Finish");
  const [context, setContext] = useState("button");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [err, setErr] = useState("");
  const [direction, setDirection] = useState("pt-en"); // "pt-en" | "en-pt"

  const glossary = useMemo(() => parseGlossary(glossaryText), [glossaryText]);

  const source_lang = direction === "pt-en" ? "pt-BR" : "en";
  const target_lang = direction === "pt-en" ? "en" : "pt-BR";

  const title = direction === "pt-en" ? "Tradução Nativa (PT → EN)" : "Tradução Nativa (EN → PT)";
  const textLabel = direction === "pt-en" ? "Texto (PT-BR)" : "Texto (EN)";
  const placeholder = direction === "pt-en"
    ? "Cole aqui o texto em português para traduzir..."
    : "Cole aqui o texto em inglês para traduzir...";

  async function onSubmit(e) {
    e.preventDefault();
    setErr("");
    setResult(null);

    if (!text.trim()) {
      setErr("Informe um texto para traduzir.");
      return;
    }

    setLoading(true);
    try {
      const data = await translate({
        text,
        glossary,
        context,
        source_lang,
        target_lang,
      });
      setResult(data);
    } catch (ex) {
      setErr(ex.message || "Falha inesperada.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container">
      <div className="card">
        <h2>{title}</h2>
        <p className="small">
          Objetivo: naturalidade + precisão técnica + consistência terminológica (glossário) + marcação de dúvidas/ambiguidade.
        </p>
      </div>

      <form className="card" onSubmit={onSubmit}>
        <div className="row">
          <div>
            <label>Direção</label>
            <select value={direction} onChange={(e) => setDirection(e.target.value)}>
              <option value="pt-en">PT → EN</option>
              <option value="en-pt">EN → PT</option>
            </select>
            <p className="small">
              A direção define <code>source_lang</code> e <code>target_lang</code> enviados ao backend.
            </p>

            <div style={{ marginTop: 12 }}>
              <label>Contexto</label>
              <select value={context} onChange={(e) => setContext(e.target.value)}>
                <option value="button">Botões</option>
                <option value="title">Títulos</option>
                <option value="instruction">Instruções</option>
                <option value="general">Geral</option>
              </select>
              <p className="small">O contexto influencia revisões e notas (ex.: UX para botões).</p>
            </div>
          </div>

          <div>
            <label>Glossário (1 por linha: termo=tradução)</label>
            <textarea
              rows={6}
              value={glossaryText}
              onChange={(e) => setGlossaryText(e.target.value)}
              placeholder="Ex.: Enviar=Submit"
            />
            <p className="small">Mantém consistência terminológica. Linhas inválidas são ignoradas.</p>
          </div>
        </div>

        <div style={{ marginTop: 12 }}>
          <label>{textLabel}</label>
          <textarea
            rows={8}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder={placeholder}
          />
        </div>

        {err && <p style={{ color: "crimson", marginTop: 10 }}>{err}</p>}

        <div style={{ marginTop: 12 }}>
          <button className="btn" disabled={loading}>
            {loading ? "Traduzindo..." : "Traduzir"}
          </button>
        </div>
      </form>

      {result && (
        <div className="card">
          <h3>Resultado</h3>

          <div style={{ marginBottom: 10 }}>
            <span className="badge">Texto traduzido</span>
            <pre>{result.translated_text}</pre>
          </div>

          <div style={{ marginBottom: 10 }}>
            <span className="badge">Glossário aplicado</span>
            {Object.keys(result.applied_glossary || {}).length === 0 ? (
              <p className="small">Nenhum termo do glossário foi aplicado.</p>
            ) : (
              <ul className="list">
                {Object.entries(result.applied_glossary).map(([k, v]) => (
                  <li key={k}>
                    <code>{k}</code> → <code>{v}</code>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div>
            <span className="badge">Notas / Dúvidas</span>
            {(!result.notes || result.notes.length === 0) ? (
              <p className="small">Sem observações.</p>
            ) : (
              <ul className="list">
                {result.notes.map((n, i) => <li key={i}>{n}</li>)}
              </ul>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
