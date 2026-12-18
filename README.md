# NSTECH | OPENTECH — Gestão de Notas Escrituradas

Aplicação web local para importar, tratar, cruzar e analisar bases de **notas fiscais de serviço escrituradas**
(CNPJ do prestador, município, data de emissão, valor total, chave de acesso, retenções de ISS, IRRF, PIS, COFINS, CSLL, INSS etc.).

* **Backend:** Python (Flask + pandas) — toda a leitura, limpeza e processamento dos dados.
* **Frontend:** HTML, CSS e JavaScript puros, separados do servidor e comunicando-se por API REST (sem bibliotecas externas, funciona offline).
* **Banco de dados:** SQLite local (`servidor/dados/nstech_notas.db`).

---

## 1. Como executar

Pré-requisito: **Python 3.10 ou superior**.

```bash
pip install -r requirements.txt
python run.py
```

O navegador abre em **http://127.0.0.1:5000**. Pronto.

Atalhos:

| Comando | O que faz |
|---|---|
| `iniciar.bat` (Windows) / `./iniciar.sh` (Linux/macOS) | Cria o ambiente virtual na 1ª vez, instala as dependências e inicia |
| `python run.py --carregar-exemplos` | Inicia já com as planilhas de `exemplos/` importadas |
| `python run.py --porta 8080` | Usa outra porta |
| `python run.py --sem-navegador` | Não abre o navegador automaticamente |
| `python -m pytest -q` | Roda os testes automatizados |
| `python exemplos/gerar_exemplos.py` | Recria as planilhas de exemplo |

> O frontend também pode ser aberto à parte (ex.: `frontend/index.html` direto do disco ou servido por outro servidor).
> Nesse caso ele procura a API em `http://127.0.0.1:5000`; para mudar, edite `frontend/js/config.js`.

---

## 2. Estrutura

```
nstech-notas/
├── servidor/                SERVIDOR (API, banco, backup) - tudo do lado do Python
│   ├── app.py               rotas da API REST (Flask)
│   ├── config.py / config.json   pastas e backup (pasta do OneDrive, semanas guardadas)
│   ├── database.py          armazenamento SQLite (documentos, histórico, edição de linhas)
│   ├── reader.py            leitura de .xlsx/.xls/.csv, todas as abas, limpeza e tipos
│   ├── utils.py             acentos corrompidos, números/datas BR, chaves, CNPJ
│   ├── lookup.py            PROCV / PROCX
│   ├── indicators.py        filtros, agregações, painel e comparação A × B
│   ├── escrituracao.py      chave de acesso x OC: escrituradas, ND (faltam) e valores
│   ├── manutencao.py        adicionar planilhas ao banco e duplicidades (chave/OC)
│   ├── backup.py            backup semanal automático (OneDrive)
│   ├── quality.py           alertas de qualidade
│   ├── exportar.py          exportação para Excel e XML
│   ├── dados/               banco SQLite (nstech_notas.db)
│   ├── backups/             pasta reserva de backups (se o OneDrive não existir)
│   └── logs/
├── frontend/                interface (HTML, CSS, JS) responsiva
│   ├── index.html
│   ├── css/style.css        cores da marca (laranja NSTECH) em variáveis no topo
│   ├── img/logo-nstech.svg  logo oficial
│   └── js/                  api.js, ui.js, charts.js e um arquivo por página
├── exemplos/                planilhas de exemplo + gerador
├── tests/                   testes automatizados (pytest)
├── run.py                   ponto de entrada (sobe o servidor + backup semanal)
├── iniciar.bat / iniciar.sh
├── requirements.txt
└── README.md
```

---

## 3. Funcionalidades

### 3.1 Importação de vários documentos
* Envio de **vários arquivos de uma vez** (`.xlsx`, `.xls`, `.csv`), arrastando ou selecionando; **todas as abas** são lidas — cada aba vira um documento.
* **Tipos identificados automaticamente**: texto, número ou data.
  Colunas identificadoras (CNPJ, chave de acesso, código, número da NF, CEP...) ficam como **texto** para preservar zeros à esquerda.
* **Tratamentos automáticos**:
  * acentos corrompidos (`SÃ£o Paulo` → `São Paulo`) e arquivos CSV em UTF-8 ou Latin-1/CP1252;
  * números brasileiros (`1.234,56`, `R$ 10,50`, `(150,00)`) e internacionais (`1,234.56`);
  * datas brasileiras (`15/03/2026`), ISO e datas reais do Excel;
  * linhas de título acima do cabeçalho, **colunas sem cabeçalho** (recebem nome `Coluna X`), nomes repetidos e **linhas vazias**;
  * separador do CSV (`;`, `,`, tab ou `|`) detectado sozinho.
* Ao final, o sistema mostra o que foi feito em cada aba (linhas removidas, cabeçalho encontrado, tipos).

### 3.2 Cruzamento (PROCV e PROCX)
* Parte de um **documento base** e aplica um ou mais cruzamentos com outros documentos (2, 3 ou mais documentos de uma vez).
* **PROCV**: correspondência exata, retorna a **primeira ocorrência** e uma coluna.
* **PROCX**: retorna **várias colunas**, pesquisa **do primeiro para o último ou do último para o primeiro**, aceita **curinga** (`*` e `?`, com `~` para o caractere literal) e **valor mais próximo** (exato ou próximo menor / exato ou próximo maior — numérico, data ou texto).
* Texto exibido quando não encontra é configurável (padrão `#N/D`).
* Chaves comparadas **sem diferenciar maiúsculas, acentos e zeros à esquerda**; opcionalmente ignorando pontuação (CNPJ com ou sem máscara).
* Cartões com **total, encontrados e não encontrados** (geral e por cruzamento) e filtro *Todos / Encontrados / Não encontrados*.
* **Exportar para Excel** e **salvar como novo documento** (fica disponível para painel, comparação e novos cruzamentos).

### 3.3 Comparação de indicadores (A × B)
* Cada indicador define **documento, coluna de agrupamento, métrica, cálculo** (soma, contagem, média, máximo, mínimo, distintos) e **filtros**.
* Filtros: igual, diferente, contém, não contém, maior, menor, entre, vazio, não vazio, está na lista — com valores no formato brasileiro.
* Resultado: **diferença absoluta (B − A)**, **variação % ((B − A) ÷ |A|)**, gráfico de barras comparativo e tabela com total.
* Grupos alinhados pelo nome (ex.: SP × SP) ou **por posição** (ex.: jan/26 × jul/26) para comparar períodos diferentes mês a mês.

### 3.4 Armazenamento
* Os dados tratados ficam no SQLite e são a base de todas as análises.
* Reimportando o mesmo arquivo/aba: **Substituir dados**, **Acrescentar linhas (histórico)** — novas colunas são adicionadas — ou **Criar novo** documento.
* Lista com busca, consulta paginada (busca em todas as colunas sem diferenciar acentos, ordenação por coluna), histórico de importações, renomear, exportar e excluir.

### 3.5 Painel e qualidade
* Cartões: registros, valores principais (Valor Total NF, Valor Líquido, Total Retenções), prestadores distintos e período.
* Gráfico por grupo (barras ou linha) com **datas agrupadas por mês**, filtros e escolha de métrica/cálculo.
* Alertas de qualidade: **duplicidades** (ex.: chave de acesso repetida — colunas configuráveis), **linhas duplicadas**,
  **colunas incompletas** (% de preenchimento por coluna), **CNPJ com dígito verificador inválido**, valores negativos e
  a regra fiscal **"ISS Retido = Sim" com Valor ISS zerado**.

---

## 4. Testando com a planilha de exemplo

A pasta `exemplos/` traz três arquivos que reproduzem a estrutura da *Base de notas escrituradas* com problemas propositais
(título acima do cabeçalho, linhas vazias, coluna sem nome, acentos corrompidos, números e datas como texto, CNPJ com e sem máscara,
chave de acesso duplicada, município em branco):

| Arquivo | Conteúdo |
|---|---|
| `Base_de_notas_escrituradas_exemplo.xlsx` | Aba *Notas Escrituradas* (181 notas) + aba *Parâmetros ISS* |
| `Cadastro_prestadores_exemplo.xlsx` | Cadastro por CNPJ (um prestador propositalmente fora do cadastro) |
| `Pagamentos_exemplo.csv` | CSV `;` em Latin-1, valores e datas no formato brasileiro |

Roteiro sugerido:
1. **Documentos** → importe os três arquivos de uma vez.
2. **Cruzamento** → base *Notas Escrituradas*; PROCV no cadastro (`CNPJ Prestador` × `CNPJ`, retorna *Categoria*);
   adicione um PROCX em *Pagamentos* (`Chave de Acesso`, retorna *Data Pagamento* e *Valor Pago*, do último para o primeiro,
   "Sem pagamento" quando não encontrar). Filtre "Não encontrados", exporte e salve.
3. **Comparação A × B** → já vem preparada com 1º × 2º semestre; troque o agrupamento para UF ou data (marque *alinhar por posição*).
4. **Painel** e **Qualidade dos dados** → veja a duplicidade da chave de acesso e o município incompleto.

Os testes automatizados (`python -m pytest -q`) fazem esse mesmo roteiro pela API.

---

## 5. API REST (resumo)

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/saude` | Status |
| GET | `/api/documentos?busca=` | Lista documentos |
| POST | `/api/importar` | multipart: `arquivos` (vários) e `modo` = substituir \| acrescentar \| novo |
| GET / PATCH / DELETE | `/api/documentos/<id>` | Detalhe (com histórico) / renomear / excluir |
| GET | `/api/documentos/<id>/dados?busca=&pagina=&tamanho=&ordenar=&direcao=` | Consulta paginada |
| GET | `/api/documentos/<id>/exportar` | Excel do documento |
| GET | `/api/documentos/<id>/painel` | Cartões, sugestões e alertas |
| POST | `/api/documentos/<id>/agregar` | `{agrupar_por, metrica, calculo, filtros, limite}` |
| GET | `/api/documentos/<id>/qualidade?colunas_unicas=A;B` | Alertas de qualidade |
| POST | `/api/cruzamento` | `{base_documento_id, passos:[...], filtro_status, pagina, tamanho}` |
| POST | `/api/cruzamento/exportar` | Mesmo corpo → arquivo .xlsx |
| POST | `/api/cruzamento/salvar` | Mesmo corpo + `nome` → novo documento |
| POST | `/api/comparacao` | `{a:{...}, b:{...}, alinhamento: nome \| posicao}` |

Exemplo de passo de cruzamento:

```json
{"tipo": "procx", "documento_id": 3, "chave_base": "CNPJ Prestador", "chave_busca": "CNPJ",
 "retornar": ["Categoria", "Responsável"], "correspondencia": "exata",
 "pesquisa": "ultimo", "se_nao_encontrado": "#N/D", "ignorar_pontuacao": true}
```

`correspondencia`: `exata` | `curinga` | `menor` | `maior` — `pesquisa`: `primeiro` | `ultimo`.

---

## 6. Personalização e manutenção

* **Identidade visual:** cores em variáveis no topo de `frontend/css/style.css` e logotipo em `frontend/img/logo-nstech.svg`
  (substitua pelos arquivos do *DashboardLogistico* para alinhar 100% à identidade).
* **Novas regras de qualidade:** `servidor/quality.py`.
* **Colunas tratadas como identificador (texto):** expressão `_RE_IDENTIFICADOR` em `servidor/reader.py`.
* **Banco de dados:** apague `servidor/dados/nstech_notas.db` para começar do zero.

---

© NSTECH | OPENTECH — Gestão de Notas Escrituradas

---

## 7. Servidor: manutenção, download e backup

Página **Manutenção do banco** (menu lateral):

| Aba | O que faz |
|---|---|
| Adicionar dados | Lê um Excel/CSV e acrescenta as linhas novas ao banco. Ignora linhas cuja **Chave de Acesso** (ou OC, se não houver chave) já existe no banco ou se repete no arquivo. |
| Duplicidades | Mostra **Chave de Acesso** e **OC** repetidas (e a combinação das duas) e permite remover mantendo a 1ª ocorrência. |
| Editar dados | Busca, edita, exclui e inclui linhas direto no banco. |
| Baixar dados | Um documento ou o servidor inteiro (.zip), em **Excel** ou **XML**. |
| Backup semanal | Estado e lista dos backups; botão "Fazer backup agora". |

**Backup semanal automático** (`servidor/backup.py`): ao iniciar o sistema e a cada hora, o servidor confere se já existe o backup da semana
(`Backup_nstech_notas_AAAA-Www.db`). Se não existir, gera uma cópia consistente do banco em
`C:\Users\09531280\OneDrive - Pepsico\Servidor - Escrituração`, troca o arquivo da mesma semana e apaga as semanas mais antigas
(padrão: guarda as 4 últimas). Ajuste em `servidor/config.json` (`pasta_backup`, `semanas_manter`).
Se a pasta do OneDrive não existir no computador, usa `servidor/backups/`.
**Restaurar:** em *Manutenção do banco → Backup semanal*, clique em **Restaurar** ao lado do backup desejado. Antes de trocar, o sistema guarda uma cópia do banco atual, então a restauração também pode ser desfeita (restaurando essa cópia).

**Cópias de segurança automáticas:** antes de excluir um documento, substituir uma importação, remover duplicadas ou restaurar, o sistema copia o banco para `servidor/dados/seguranca/` e guarda as 3 últimas (`copias_seguranca_manter` em `servidor/config.json`). Se o banco estragar de vez, o procedimento manual continua valendo: feche o sistema e copie um backup para `servidor/dados/nstech_notas.db`.

## 8. Escrituração por OC
Página **Escrituração por OC** e bloco no **Painel de indicadores**: cruza a chave de acesso da base de notas com as Bases de OC.
Com OC = escriturada; sem OC = **ND** (falta escriturar). Mostra quantidade, porcentagem e total em valor (R$).