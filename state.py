import reflex as rx
import requests

class ProductState(rx.State):
    produtos: list[dict] = []
    categorias: list[dict] = []
    categoria_selecionada: str = "Todas"

    def carregar_dados(self):
        url_produtos = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/produto"
        url_categorias = "https://x8ki-letl-twmt.n7.xano.io/api:vForgZRM/categoria"
        
        try:
            # Busca produtos
            res_prod = requests.get(url_produtos)
            if res_prod.status_code == 200:
                self.produtos = res_prod.json()
            
            # Busca categorias
            res_cat = requests.get(url_categorias)
            if res_cat.status_code == 200:
                self.categorias = res_cat.json()
                
            print("Dados carregados do Xano com sucesso!")
        except Exception as e:
            print(f"Erro ao carregar dados do Xano: {e}")