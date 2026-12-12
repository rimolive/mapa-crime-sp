import pandas as pd

from ssp_scraper.excel_processor import ExcelProcessor
from ssp_scraper.link_estatistica import LinkEstatistica


def test_processar_link_salva_abas_de_dados_com_metadados(tmp_path, monkeypatch):
    processor = ExcelProcessor(tmp_path)
    item = LinkEstatistica(
        coluna="Base de Dados",
        tipo_crime="Furto",
        texto_link="Planilha",
        url="https://example.test/arquivo.xlsx",
    )
    abas = {
        "Descrição": pd.DataFrame({"informação": ["metadados"]}),
        "Dados": pd.DataFrame({"bairro": ["Sé"], "quantidade": [2]}),
    }

    monkeypatch.setattr(
        processor,
        "_baixar_arquivo",
        lambda url, destino: destino.write_bytes(b"planilha de teste"),
    )
    monkeypatch.setattr(
        "ssp_scraper.excel_processor.pd.read_excel",
        lambda *args, **kwargs: abas,
    )

    registros = processor.processar_link(item)

    caminho_csv = (
        tmp_path
        / "dados_extraidos"
        / "Base de Dados"
        / "Furto"
        / "arquivo__Dados.csv"
    )
    assert caminho_csv.is_file()
    assert len(registros) == 1
    assert registros[0]["aba"] == "Dados"

    dados = pd.read_csv(caminho_csv, sep=";", encoding="utf-8-sig")
    assert dados.loc[0, "origem_coluna"] == "Base de Dados"
    assert dados.loc[0, "tipo_crime"] == "Furto"
    assert dados.loc[0, "aba_origem"] == "Dados"
    assert dados.loc[0, "bairro"] == "Sé"
    assert dados.loc[0, "quantidade"] == 2


def test_processar_link_sem_abas_de_dados_retorna_lista_vazia(
    tmp_path, monkeypatch
):
    processor = ExcelProcessor(tmp_path)
    item = LinkEstatistica(
        coluna="Base de Dados",
        tipo_crime="Furto",
        texto_link="Planilha",
        url="https://example.test/arquivo.xlsx",
    )

    monkeypatch.setattr(
        processor,
        "_baixar_arquivo",
        lambda url, destino: destino.write_bytes(b"planilha de teste"),
    )
    monkeypatch.setattr(
        "ssp_scraper.excel_processor.pd.read_excel",
        lambda *args, **kwargs: {
            "Descrição": pd.DataFrame({"informação": ["metadados"]})
        },
    )

    assert processor.processar_link(item) == []
