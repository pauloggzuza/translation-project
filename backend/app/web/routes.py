from fastapi import APIRouter, HTTPException
from app.schemas.translation import TranslateRequest, TranslateResponse
from app.services.translation_usecase import TranslateUseCase
from app.services.translator_argos import ArgosTranslator
# from app.services.translator_stub import StubTranslator  # se quiser alternar

router = APIRouter()

# Composição: use Argos (offline)
usecase = TranslateUseCase(translator=ArgosTranslator())
# Se quiser usar Stub em vez de Argos, comente a linha acima e descomente:
# usecase = TranslateUseCase(translator=StubTranslator())


@router.get("/")
def root():
    return {
        "name": "Traducao Comum API",
        "docs": "/docs",
        "health": "/health",
        "translate": "/translate",
        "version": "1.0.0",
    }


@router.get("/health")
def health():
    return {"status": "ok", "service": "traducao-comum", "version": "1.0.0"}


@router.post("/translate", response_model=TranslateResponse)
def translate(payload: TranslateRequest):
    if not payload.text:
        raise HTTPException(status_code=400, detail="Campo 'text' não pode ser vazio.")

    try:
        translated_text, applied, notes = usecase.execute(
            text=payload.text,
            glossary=payload.glossary,
            context=payload.context,
            source_lang=payload.source_lang,
            target_lang=payload.target_lang,
        )
    except ValueError as e:
        # Erros de par de idioma/modelo Argos ausente viram 400 (mensagem amigável)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Qualquer outro erro vira 500 com mensagem mínima (sem stacktrace para o cliente)
        raise HTTPException(status_code=500, detail=f"Erro interno ao traduzir: {e}")

    return TranslateResponse(
        translated_text=translated_text,
        applied_glossary=applied,
        notes=notes,
    )
