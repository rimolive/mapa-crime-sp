import re


class SanitizadorTexto:
    """Limpa textos usados como nomes de diretórios e arquivos."""

    @staticmethod
    def limpar(nome: str, limite: int = 100) -> str:
        nome_limpo = re.sub(r'[\\/*?:"<>|\n\r\t]', "_", nome)
        nome_limpo = re.sub(r"\s+", " ", nome_limpo).strip()
        return nome_limpo[:limite] if nome_limpo else "sem_categoria"
