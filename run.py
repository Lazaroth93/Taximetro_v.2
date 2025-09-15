import subprocess
import sys
import webbrowser


def run_cli(python_exe: str = None):
    exe = python_exe or sys.executable
    subprocess.run([exe, "taximetro.py"]) 


def run_streamlit(python_exe: str = None, port: int = 8501):
    exe = python_exe or sys.executable
    # streamlit debe estar instalado en el entorno actual
    subprocess.Popen([exe.replace("python.exe", "streamlit.exe"), "run", "taximetro_streamlit.py", "--server.port", str(port)])
    url = f"http://localhost:{port}"
    print(f"Abriendo {url} en el navegador...")
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main():
    print("\n=== Taxímetro F5 ===")
    print("1) Ejecutar CLI")
    print("2) Ejecutar Streamlit (puerto 8501)")
    print("3) Ejecutar Streamlit (puerto personalizado)")
    print("0) Salir")

    choice = input("> Selecciona una opción: ").strip()
    if choice == "1":
        run_cli()
    elif choice == "2":
        run_streamlit(port=8501)
    elif choice == "3":
        port_input = input("Puerto (ej. 8503): ").strip()
        try:
            port = int(port_input)
        except ValueError:
            print("Puerto no válido; usando 8503")
            port = 8503
        run_streamlit(port=port)
    elif choice == "0":
        print("Saliendo...")
        return
    else:
        print("Opción no válida")


if __name__ == "__main__":
    main()
