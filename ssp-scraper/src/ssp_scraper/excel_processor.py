from dataclasses import asdict
from pathlib import Path

import pandas as pd
import requests

from .link_estatistica import LinkEstatistica
from .sanitizador_texto import SanitizadorTexto


class ExcelProcessor:
    """Baixa planilhas da SSP-SP e salva os dados de cada aba em CSV."""

    def __init__(self, pasta_saida: str | Path, timeout: int = 60):
        self.pasta_saida = Path(pasta_saida)
        self.pasta_brutos = self.pasta_saida / "xlsx_originais"
        self.pasta_processados = self.pasta_saida / "dados_extraidos"
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

        self.pasta_brutos.mkdir(parents=True, exist_ok=True)
        self.pasta_processados.mkdir(parents=True, exist_ok=True)

    def _baixar_arquivo(self, url: str, destino: Path) -> None:
        resposta = self.session.get(url, timeout=self.timeout)
        resposta.raise_for_status()
        destino.write_bytes(resposta.content)

    def processar_link(self, item: LinkEstatistica) -> list[dict]:
        """Baixa a planilha, ignora a primeira aba e salva as demais."""
        subpasta = (
            Path(SanitizadorTexto.limpar(item.coluna))
            / SanitizadorTexto.limpar(item.tipo_crime)
        )
        dir_bruto = self.pasta_brutos / subpasta
        dir_proc = self.pasta_processados / subpasta
        dir_bruto.mkdir(parents=True, exist_ok=True)
        dir_proc.mkdir(parents=True, exist_ok=True)

        caminho_xlsx = dir_bruto / item.nome_arquivo
        self._baixar_arquivo(item.url, caminho_xlsx)

        todas_abas = pd.read_excel(caminho_xlsx, sheet_name=None, engine="openpyxl")
        nomes_abas = list(todas_abas.keys())

        if len(nomes_abas) < 2:
            print(f"  -> Aviso: '{item.nome_arquivo}' não possui abas de dados além da descrição.")
            return []

        registros_salvos = []
        base_nome = caminho_xlsx.stem

        for nome_aba in nomes_abas[1:]:
            df = todas_abas[nome_aba].copy()
            df = df.dropna(how="all")

            df.insert(0, "origem_coluna", item.coluna)
            df.insert(1, "tipo_crime", item.tipo_crime)
            df.insert(2, "aba_origem", nome_aba)
            df.insert(3, "arquivo_origem", item.nome_arquivo)

            nome_csv = f"{base_nome}__{SanitizadorTexto.limpar(nome_aba)}.csv"
            caminho_csv = dir_proc / nome_csv
            df.to_csv(caminho_csv, index=False, sep=";", encoding="utf-8-sig")

            registros_salvos.append({
                **asdict(item),
                "aba": nome_aba,
                "linhas_extraidas": len(df),
                "caminho_csv": str(caminho_csv),
            })
            print(f"  -> Salvo: {caminho_csv} ({len(df)} linhas)")

        return registros_salvos
