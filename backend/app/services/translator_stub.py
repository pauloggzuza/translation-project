from typing import Dict, List
from app.domain.ports import TranslatorPort


def sanitize_glossary(glossary: Dict[str, str] | None) -> Dict[str, str]:
    if not glossary:
        return {}
    clean: Dict[str, str] = {}
    for k, v in glossary.items():
        if isinstance(k, str) and isinstance(v, str):
            kk = k.strip()
            vv = v.strip()
            if kk and vv:
                clean[kk] = vv
    return clean


class StubTranslator(TranslatorPort):
    """
    Implementação placeholder.
    - Aplica glossário por substituição direta
    - Marca possíveis ambiguidades
    - Mantém um hook para regras por contexto (UI text)
    """

    def translate(self, text: str, glossary: Dict[str, str], context: str | None) -> tuple[str, Dict[str, str], list[str]]:
        applied: Dict[str, str] = {}
        out = text

        # aplica glossário
        for src, dst in glossary.items():
            if src in out:
                out = out.replace(src, dst)
                applied[src] = dst

        notes: List[str] = []

        # marca ambiguidade simples
        ambiguous = ["isso", "aquilo", "aquele", "aquela", "este", "esta", "tal", "assim", "coisa"]
        if any(tok in text.lower() for tok in ambiguous):
            notes.append("Possível ambiguidade: pronomes/demonstrativos detectados; revisar contexto na plataforma.")

        # nota por texto longo sem glossário
        if len(text) > 180 and not glossary:
            notes.append("Texto longo sem glossário: pode haver risco de inconsistência terminológica.")

        # regra simples por contexto (ex.: botões devem ser curtos)
        if context and context.lower() in ("botao", "botão", "button") and len(out) > 40:
            notes.append("Contexto 'botão': texto ficou longo; considere encurtar para UX.")

        return out, applied, notes
