from typing import Dict, Protocol, Optional

class TranslatorPort(Protocol):
    def translate(
        self,
        text: str,
        glossary: Dict[str, str],
        context: Optional[str],
        source_lang: str,
        target_lang: str,
    ) -> tuple[str, Dict[str, str], list[str]]:
        ...
