import pytest

from ssp_scraper.sanitizador_texto import SanitizadorTexto


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        (" Furto/\nveículo? ", "Furto__veículo_"),
        ("", "sem_categoria"),
        ("a" * 105, "a" * 100),
    ],
)
def test_limpar_prepara_texto_para_nome_de_arquivo(entrada, esperado):
    assert SanitizadorTexto.limpar(entrada) == esperado
