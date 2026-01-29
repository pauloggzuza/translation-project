from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from argostranslate import translate as argos_translate
from app.domain.ports import TranslatorPort
import time


LANG_MAP: Dict[str, str] = {
    "pt-BR": "pt",   # se você instalar "pb", troque para "pb"
    "pt": "pt",
    "pb": "pb",
    "en": "en",
    "en-US": "en",
    "en-GB": "en",
}


def _norm_lang(lang: str) -> str:
    """Normaliza códigos de idioma para os códigos usados pelo Argos."""
    if not lang:
        return lang
    return LANG_MAP.get(lang, lang)


def _split_text(text: str, max_chars: int = 1200) -> List[str]:
    """Divide texto preservando quebras de linha, para evitar travar em textos grandes."""
    parts: List[str] = []
    buf = ""
    for line in text.splitlines(True):  # True mantém \n
        if len(buf) + len(line) > max_chars and buf.strip():
            parts.append(buf)
            buf = ""
        buf += line
    if buf.strip():
        parts.append(buf)
    return parts


def _ensure_pair_installed(src: str, tgt: str) -> None:
    """
    Valida de forma compatível com versões diferentes do argostranslate.
    Não depende de atributos internos (como .translations).
    """
    installed = argos_translate.get_installed_languages()
    codes = {getattr(l, "code", None) for l in installed}

    if src not in codes:
        raise ValueError(
            f"Idioma de origem '{src}' não está instalado no Argos. "
            f"Instale o modelo correspondente (ex.: {src}->{tgt})."
        )

    if tgt not in codes:
        raise ValueError(
            f"Idioma de destino '{tgt}' não está instalado no Argos. "
            f"Instale o modelo correspondente (ex.: {src}->{tgt})."
        )

    # Teste prático do par: se não existir modelo src->tgt, geralmente lança exceção
    try:
        _ = argos_translate.translate("test", src, tgt)
    except Exception:
        raise ValueError(
            f"Par de tradução '{src}->{tgt}' não está instalado no Argos. "
            f"Instale o modelo '{src}->{tgt}' para habilitar esta direção."
        )


class ArgosTranslator(TranslatorPort):
    def translate(
        self,
        text: str,
        glossary: Dict[str, str],
        context: Optional[str],
        source_lang: str,
        target_lang: str,
    ) -> Tuple[str, Dict[str, str], List[str]]:

        src = _norm_lang(source_lang)
        tgt = _norm_lang(target_lang)

        # valida par instalado antes de traduzir (evita 500 inesperado)
        _ensure_pair_installed(src, tgt)

        start = time.time()

        chunks = _split_text(text, max_chars=1200)
        translated_chunks: List[str] = []

        for chunk in chunks:
            translated_chunks.append(argos_translate.translate(chunk, src, tgt))

        translated = "".join(translated_chunks)

        # aplica glossário por substituição direta no texto final
        applied: Dict[str, str] = {}
        out = translated
        for src_term, dst_term in (glossary or {}).items():
            if src_term and dst_term and src_term in out:
                out = out.replace(src_term, dst_term)
                applied[src_term] = dst_term

        notes: List[str] = []
        elapsed = time.time() - start
        notes.append(
            f"Direction: {source_lang} -> {target_lang} | chunks: {len(chunks)} | time: {elapsed:.2f}s"
        )

        # heurística simples de ambiguidade só quando a fonte é PT
        if src in ("pt", "pb"):
            ambiguous = ["isso", "aquilo", "aquele", "aquela", "este", "esta", "tal", "assim", "coisa"]
            if any(tok in text.lower() for tok in ambiguous):
                notes.append("Possível ambiguidade (PT): pronomes/demonstrativos; revisar contexto.")

        # dica de UX quando contexto for botões e texto ficar grande
        if context and context.lower() in ("button", "botao", "botão") and len(out) > 60:
            notes.append("Contexto 'botão': tradução longa; considere encurtar para melhor UX.")

        return out, applied, notes
