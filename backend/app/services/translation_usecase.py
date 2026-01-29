from typing import Dict, Optional
from app.domain.ports import TranslatorPort
from app.services.translator_stub import sanitize_glossary  # onde estiver

class TranslateUseCase:
    def __init__(self, translator: TranslatorPort) -> None:
        self._translator = translator

    def execute(
        self,
        text: str,
        glossary: Dict[str, str] | None,
        context: Optional[str],
        source_lang: str,
        target_lang: str,
    ) -> tuple[str, Dict[str, str], list[str]]:
        clean_glossary = sanitize_glossary(glossary)
        return self._translator.translate(
            text=text,
            glossary=clean_glossary,
            context=context,
            source_lang=source_lang,
            target_lang=target_lang,
        )
