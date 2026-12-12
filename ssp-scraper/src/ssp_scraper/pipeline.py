import pandas as pd

from .excel_processor import ExcelProcessor
from .scraper import SSPScraper


class SSPPipeline:
    """Coordena a coleta de links e o processamento das planilhas."""

    def __init__(self, scraper: SSPScraper, processor: ExcelProcessor):
        self.scraper = scraper
        self.processor = processor

    def executar(self) -> pd.DataFrame:
        links = self.scraper.coletar_links()
        print(f"\nTotal de links mapeados: {len(links)}\n")

        if not links:
            print("Nenhum link .xlsx encontrado.")
            return pd.DataFrame()

        catalogo_geral = []
        for idx, item in enumerate(links, start=1):
            print(f"[{idx}/{len(links)}] [{item.coluna} > {item.tipo_crime}] Baixando {item.nome_arquivo}...")
            try:
                registros = self.processor.processar_link(item)
                catalogo_geral.extend(registros)
            except Exception as erro:
                print(f"  -> Erro ao processar {item.url}: {erro}")

        df_catalogo = pd.DataFrame(catalogo_geral)
        if not df_catalogo.empty:
            caminho_indice = self.processor.pasta_saida / "_indice_geral_extracao.csv"
            df_catalogo.to_csv(caminho_indice, index=False, sep=";", encoding="utf-8-sig")
            print(f"\nÍndice geral salvo em: {caminho_indice}")

        print(f"\nExtração concluída! Arquivos em: {self.processor.pasta_saida.resolve()}")
        return df_catalogo
