Mapa da Criminalidade de SP
---------------------------
A partir dos dados da Secretaria de Segurança Pública (SSP) do Estado de São Paulo
espera-se criar um mapa contendo dados temporais sobre as ocorrências de crime, e
com isso podendo visualizar diretamente no mapa onde ocorreram esses crimes.

Planos para o projeto
---------------------
* Incluir todos os dados da SSP desde 2003
* Incluir todos os crimes
* Adicionar uma seção dedicada para estatísticas
* Usar Machine Learning para identificar o risco do cidadão em determinadas regiões
para os tipos de crime reportados nos dados

Como posso contribuir?
----------------------
Criando uma issue reportando qualquer error (seja na página ou nos dados) ou enviando
Pull Requests com melhorias.

Como executar os testes de navegação
------------------------------------
Os testes usam Playwright e iniciam o site Jekyll localmente. É necessário ter Node.js 20+
e Ruby 3.1+ com Bundler instalados. Os testes acessam os recursos de mapa/CDN pela internet.

Na primeira execução, instale as dependências:

```sh
bundle install
npm ci
npx playwright install chromium
```

Execute os testes sempre que quiser validar a navegação e o mapa:

```sh
npm test
```

Para executar os testes em modo interativo:

```sh
npm run test:ui
```

Publicação no GitHub Pages
--------------------------
O site é compilado e publicado pelo workflow `.github/workflows/pages.yml`. Nas
configurações do repositório, defina Pages > Build and deployment > Source como
GitHub Actions para usar esse workflow.
