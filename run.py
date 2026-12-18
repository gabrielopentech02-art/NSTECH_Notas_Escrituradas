"""
Inicia o sistema NSTECH | OPENTECH - Gestão de Notas Escrituradas.

    python run.py                 -> sobe a API + interface em http://127.0.0.1:5000
    python run.py --porta 8080    -> usa outra porta
    python run.py --sem-navegador -> não abre o navegador automaticamente
    python run.py --carregar-exemplos -> importa as planilhas da pasta exemplos/ ao iniciar
"""
import argparse
import threading
import webbrowser
from pathlib import Path

from servidor import backup
from servidor.app import criar_app
from servidor.reader import ler_caminho

RAIZ = Path(__file__).resolve().parent


def carregar_exemplos(app):
    banco = app.config["BANCO"]
    for arq in sorted((RAIZ / "exemplos").glob("*")):
        if arq.suffix.lower() not in (".xlsx", ".xls", ".csv"):
            continue
        for aba in ler_caminho(arq):
            existente = banco.localizar_por_origem(arq.name, aba.aba)
            banco.salvar_tabela(aba.nome_documento, aba.dados, aba.colunas, arquivo=arq.name, aba=aba.aba,
                                modo="substituir", avisos=aba.avisos,
                                documento_id=existente["id"] if existente else None)
            print(f"  exemplo importado: {aba.nome_documento} ({len(aba.dados)} linhas)")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="NSTECH | OPENTECH - Gestão de Notas Escrituradas")
    p.add_argument("--porta", type=int, default=5000)
    p.add_argument("--sem-navegador", action="store_true")
    p.add_argument("--carregar-exemplos", action="store_true")
    args = p.parse_args()

    app = criar_app()
    # backup semanal do banco (OneDrive; veja servidor/config.json)
    app.config["BACKUP_THREAD"] = backup.iniciar_agendador(app.config["BANCO"].caminho)
    if args.carregar_exemplos:
        carregar_exemplos(app)
    url = f"http://127.0.0.1:{args.porta}"
    print("=" * 60)
    print(" NSTECH | OPENTECH - Gestão de Notas Escrituradas")
    print(f" Acesse: {url}   (Ctrl+C para encerrar)")
    print("=" * 60)
    if not args.sem_navegador:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=args.porta, debug=False)
