import reflex as rx
import requests

class ProductState(rx.State):
    # Lista onde guardaremos os produtos do Suplementa+ trazidos do Xano
    produtos: list[dict] = []

    def carregar_produtos(self):
        url_xano = "https://x8ki-let1-twmt.n7.xano.io/api:vForgZRM/produto"
        
        try:
            resposta = requests.get(url_xano)
            if resposta.status_code == 200:
                self.produtos = resposta.json()
                print("Produtos do Suplementa+ carregados do Xano!")
            else:
                print(f"Erro no Xano: Status {resposta.status_code}")
        except Exception as e:
            print(f"Erro de conexão com o Xano: {e}")