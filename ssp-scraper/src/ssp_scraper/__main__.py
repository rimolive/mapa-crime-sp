from .excel_processor import ExcelProcessor
from .pipeline import SSPPipeline
from .scraper import SSPScraper


URL_SSP = "https://www.ssp.sp.gov.br/estatistica/consultas"
PASTA_DESTINO = "./dados_ssp_sp_poo"


def main() -> None:
    scraper = SSPScraper(url=URL_SSP, headless=True)
    processor = ExcelProcessor(pasta_saida=PASTA_DESTINO)
    pipeline = SSPPipeline(scraper=scraper, processor=processor)
    pipeline.executar()


if __name__ == "__main__":
    main()
