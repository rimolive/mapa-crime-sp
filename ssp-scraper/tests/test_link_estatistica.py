from ssp_scraper.link_estatistica import LinkEstatistica


def test_nome_arquivo_ignora_parametros_da_url():
    item = LinkEstatistica(
        coluna="Base de Dados",
        tipo_crime="Furto",
        texto_link="Planilha",
        url="https://example.test/arquivo.xlsx?download=1",
    )

    assert item.nome_arquivo == "arquivo.xlsx"
