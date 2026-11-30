"""
Abre a interface numa janela própria (sem cara de navegador).
Rodar com:  python desktop.py

Por baixo dos panos: inicia o Streamlit em segundo plano e mostra
a página dele dentro de uma janela nativa (pywebview).
Ao fechar a janela, o Streamlit também é encerrado.
"""

import socket
import subprocess
import sys
import time
from pathlib import Path

import webview


def porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def esperar_servidor(porta: int, limite: float = 30) -> None:
    inicio = time.time()
    while time.time() - inicio < limite:
        try:
            with socket.create_connection(("127.0.0.1", porta), timeout=0.5):
                return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError("O Streamlit não iniciou a tempo.")


def main():
    porta = porta_livre()
    app = Path(__file__).with_name("app.py")
    servidor = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(app),
         "--server.headless", "true", "--server.port", str(porta),
         "--server.address", "127.0.0.1", "--browser.gatherUsageStats", "false"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        esperar_servidor(porta)
        webview.create_window("Método de Gauss-Jordan — GAAL", f"http://127.0.0.1:{porta}",
                              width=1280, height=860, min_size=(900, 600))
        webview.start()
    finally:
        servidor.terminate()


if __name__ == "__main__":
    main()
