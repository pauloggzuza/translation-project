from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, Field, constr


class TranslateRequest(BaseModel):
    source_lang: Literal["pt-BR", "pt", "en"] = "pt-BR"
    target_lang: Literal["en", "en-US", "en-GB", "pt-BR"] = "en"

    text: constr(strip_whitespace=True, min_length=1, max_length=20000) = Field(
        description="Texto a ser traduzido."
    )

    glossary: Optional[Dict[str, str]] = Field(
        default=None,
        description="Termo_origem -> Termo_destino (consistência terminológica)."
    )

    context: Optional[str] = Field(
        default=None,
        description="Contexto do texto (ex.: botão, título, instruções)."
    )


class TranslateResponse(BaseModel):
    translated_text: str
    applied_glossary: Dict[str, str] = Field(default_factory=dict)
    notes: List[str] = Field(default_factory=list)
