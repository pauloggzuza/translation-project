import sys
from argostranslate import package

def main():
    if len(sys.argv) < 2:
        print("Uso: python install_argos_model.py <caminho_para_.argosmodel>")
        raise SystemExit(1)

    model_path = sys.argv[1]
    package.install_from_path(model_path)
    print(f"OK: modelo instalado de {model_path}")

if __name__ == "__main__":
    main()
