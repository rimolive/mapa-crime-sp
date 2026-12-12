import os
from dataclasses import dataclass


@dataclass(frozen=True)
class LinkEstatistica:
    """Representa um arquivo Excel publicado pela SSP-SP."""

    coluna: str
    tipo_crime: str
    texto_link: str
    url: str

    @property
    def nome_arquivo(self) -> str:
        return os.path.basename(self.url.split("?")[0])
