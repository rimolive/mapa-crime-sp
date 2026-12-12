from urllib.parse import urljoin

from playwright.sync_api import Page, sync_playwright

from .link_estatistica import LinkEstatistica


class SSPScraper:
    """Abre a página da SSP-SP e extrai os links para arquivos Excel."""

    SCRIPT_DOM = """
    () => {
        const resultados = [];
        const links = Array.from(document.querySelectorAll('a[href*=".xlsx" i]'));

        function encontrarCabecalhoProximo(elemento) {
            let atual = elemento;
            while (atual && atual !== document.body) {
                let irmao = atual.previousElementSibling;
                while (irmao) {
                    if (/^H[1-6]$/.test(irmao.tagName) ||
                        irmao.classList.contains('titulo') ||
                        irmao.querySelector('h1, h2, h3, h4, h5, h6, strong')) {
                        const texto = irmao.innerText.trim();
                        if (texto && texto.length < 120 && !texto.toLowerCase().includes('.xlsx')) {
                            return texto.split('\\n')[0].trim();
                        }
                    }
                    irmao = irmao.previousElementSibling;
                }
                atual = atual.parentElement;
            }
            return "Geral";
        }

        function encontrarColuna(elemento) {
            let atual = elemento;
            while (atual && atual !== document.body) {
                const textoBloco = atual.innerText || "";
                const temSP156 = /dados\\s*sp\\s*156/i.test(textoBloco);
                const temBaseDados = /base\\s*de\\s*dados/i.test(textoBloco);

                if (temSP156 && !temBaseDados) return "Dados SP 156";
                if (temBaseDados && !temSP156) return "Base de Dados";

                let irmao = atual.previousElementSibling;
                while (irmao) {
                    const txt = (irmao.innerText || "").trim();
                    if (/^dados\\s*sp\\s*156$/i.test(txt)) return "Dados SP 156";
                    if (/^base\\s*de\\s*dados$/i.test(txt)) return "Base de Dados";
                    irmao = irmao.previousElementSibling;
                }
                atual = atual.parentElement;
            }
            return "Nao_Identificado";
        }

        for (const a of links) {
            const href = a.getAttribute('href');
            if (!href) continue;
            resultados.push({
                coluna: encontrarColuna(a),
                tipo_crime: encontrarCabecalhoProximo(a),
                texto_link: (a.innerText || "").trim(),
                href: href
            });
        }
        return resultados;
    }
    """

    def __init__(self, url: str, headless: bool = True, timeout: int = 60000):
        self.url = url
        self.headless = headless
        self.timeout = timeout
        self.user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )

    def _expandir_accordions(self, page: Page) -> None:
        """Expande menus colapsados caso existam na página."""
        seletores = [
            "[aria-expanded='false']",
            ".accordion-button.collapsed",
            "mat-expansion-panel-header[aria-expanded='false']",
        ]
        for seletor in seletores:
            for botao in page.query_selector_all(seletor):
                try:
                    botao.click(timeout=1000)
                    page.wait_for_timeout(200)
                except Exception:
                    pass

    def coletar_links(self) -> list[LinkEstatistica]:
        """Abre o navegador, extrai os links e remove duplicatas."""
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=self.headless)
            context = browser.new_context(user_agent=self.user_agent)
            page = context.new_page()

            print(f"Acessando {self.url}...")
            page.goto(self.url, wait_until="networkidle", timeout=self.timeout)
            page.wait_for_selector("a", timeout=20000)

            self._expandir_accordions(page)
            dados_brutos = page.evaluate(self.SCRIPT_DOM)
            browser.close()

        links_unicos: dict[tuple[str, str, str], LinkEstatistica] = {}
        for item in dados_brutos:
            url_completa = urljoin(self.url, item["href"])
            link_obj = LinkEstatistica(
                coluna=item["coluna"],
                tipo_crime=item["tipo_crime"],
                texto_link=item["texto_link"],
                url=url_completa,
            )
            chave = (link_obj.coluna, link_obj.tipo_crime, link_obj.url)
            links_unicos[chave] = link_obj

        return list(links_unicos.values())
