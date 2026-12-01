"""Mantém o dashboard do Streamlit Cloud acordado.

O Streamlit gratuito hiberna o app sem visitas. Acordar exige navegador
(o pedido de resume sem a página aberta volta 403). Este script abre o app
num Chromium sem tela, clica no botão de acordar se ele aparecer e confere
a saúde do app. Sai com erro se o app não ficar de pé, para a falha aparecer
no Actions.
"""
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

URL = "https://cvm-monitor-irbqwb5qenqvuulsfgrtbh.streamlit.app/"
HEALTH = URL + "~/+/_stcore/health"


def saudavel() -> bool:
    try:
        with urllib.request.urlopen(HEALTH, timeout=20) as r:
            return r.status == 200
    except Exception:
        return False


def main() -> int:
    print("Saúde antes:", "ok" if saudavel() else "app dormindo/fora")
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pag = nav.new_page()
        pag.goto(URL, wait_until="domcontentloaded", timeout=90_000)
        botao = pag.get_by_text("get this app back up", exact=False)
        try:
            botao.first.wait_for(timeout=30_000)
            print("App dormindo: clicando para acordar.")
            botao.first.click()
        except Exception:
            texto = pag.inner_text("body")[:300].replace("\n", " ")
            print("Botão de acordar não apareceu. Página diz:", texto)
            if "Error running app" in texto:
                print("O app está em ERRO no Streamlit Cloud, não dormindo. "
                      "Precisa de Reboot em share.streamlit.io (Manage app).")
        # Fica na página enquanto o app sobe; a sessão aberta conta como visita.
        for _ in range(30):
            if saudavel():
                break
            time.sleep(10)
        time.sleep(20)
        nav.close()

    ok = saudavel()
    print("Saúde depois:", "ok" if ok else "FALHOU")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
