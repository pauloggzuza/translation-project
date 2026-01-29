from argostranslate import package, translate

package.update_package_index()
available = package.get_available_packages()

def find(fr, to):
    for p in available:
        if p.from_code == fr and p.to_code == to:
            return p
    return None

def install(fr, to):
    p = find(fr, to)
    if not p:
        print(f"[SKIP] pacote {fr}->{to} não encontrado no índice")
        return False
    print(f"[OK] baixando {fr}->{to} ...")
    path = p.download()
    print(f"[OK] instalando {fr}->{to} ...")
    package.install_from_path(path)
    return True

# Preferir Português BR (pb), depois cair para Português (pt)
# EN -> PT-BR
ok_en = install("en", "pb") or install("en", "pt")
# PT-BR -> EN
ok_pt = install("pb", "en") or install("pt", "en")

langs = translate.get_installed_languages()
print("Instalados:", [l.code for l in langs])

if not ok_en or not ok_pt:
    print("\n[AVISO] Pode ter faltado um dos sentidos.")
    print("        Verifique se instalou EN->PB/PT e PB/PT->EN.")
