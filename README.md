# Tradução Comum (PT ↔ EN) — FastAPI + Argos (Offline) + React

Aplicação de tradução com foco em **naturalidade**, **precisão técnica** e **consistência terminológica** via **glossário**, com marcação de **dúvidas/ambiguidade**.

- **Backend:** FastAPI + Argos Translate (offline)
- **Frontend:** React + Vite

> Objetivo: Traduzir conteúdo mantendo naturalidade, precisão técnica e linguagem apropriada para marketplace.

---

## ✨ Funcionalidades

- Tradução **PT ↔ EN** (offline via Argos, conforme modelos instalados)
- **Glossário** para consistência terminológica (aplicado por substituição direta pós-tradução)
- Campo de **contexto** (ex.: button/title/instruction) para notas e revisão
- **Notas automáticas** (ex.: ambiguidade em PT, sugestões de UX para botões)
- API com **Swagger** e healthcheck

---

## 📦 Estrutura do projeto


> Pastas **.venv** e **node_modules** são geradas localmente e não devem ir para o GitHub.

---

## ✅ Requisitos

### Windows (principal)
- **Python 3.11+** (recomendado 3.12)
- **Node.js 18+** (recomendado 20)
- **npm** (vem junto com Node)
- (Opcional) **Git** para clonar/publicar no GitHub

Verifique versões:
```powershell
python --version
node --version
npm --version
