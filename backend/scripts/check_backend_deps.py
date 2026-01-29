import importlib.util, sys
mods = ["uvicorn", "fastapi", "pydantic", "argostranslate"]
missing = [m for m in mods if importlib.util.find_spec(m) is None]
if missing:
    print("MISSING:", ",".join(missing))
    sys.exit(1)
print("OK")
