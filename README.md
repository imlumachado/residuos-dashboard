# Dashboard de Resíduos Sólidos Urbanos

Pipeline em Python que extrai dados de resíduos coletados a partir de relatórios
mensais em PDF (relatórios do SINIR), consolida em uma base única e apresenta
um dashboard interativo no Streamlit.

## Funcionalidades

- **Extração automática** de PDFs em dois formatos distintos (A e B), com fallback de OCR para PDFs escaneados.
- **Limpeza e padronização** de valores (números em formato brasileiro, datas, unidades, tipos de resíduos e destinadores).
- **Validação** com relatório de erros (dados faltantes, tipos desconhecidos, duplicados).
- **Consolidação** em `residuos.parquet`, `residuos.csv` e `residuos.xlsx`.
- **Processamento incremental** por hash dos PDFs: apenas arquivos novos são processados a cada execução.
- **Dashboard interativo** com KPIs, tendência mensal, distribuição por tipo de resíduo, destinador e unidade.

## Estrutura do projeto

```
residuos-dashboard/
├── app/
│   ├── main.py                 # Ponto de entrada do pipeline
│   ├── models.py               # Definições de domínio (tipos, unidades, destinadores)
│   ├── extractors/             # Extração de PDFs
│   │   ├── extractor.py        # Orquestração e detecção de formato
│   │   ├── format_a.py         # Parser do formato A
│   │   ├── format_b.py         # Parser do formato B
│   │   ├── pdf_reader.py       # Leitura de texto/campos
│   │   └── ocr.py              # OCR para PDFs escaneados
│   ├── services/
│   │   ├── cleaner.py          # Limpeza e padronização
│   │   ├── validator.py        # Validação de registros
│   │   ├── consolidator.py     # Consolidação e controle incremental
│   │   └── normalizer.py       # Normalização para a base final
│   └── dashboard/
│       ├── app.py              # Dashboard Streamlit
│       └── data.py             # Carga de dados para o dashboard
├── data/
│   ├── pdfs/                   # PDFs mensais de origem
│   ├── processed/              # Controle de processamento (hash)
│   └── output/                 # Base consolidada gerada
├── docs/                       # Documentação das fases de desenvolvimento
├── tests/                      # Testes (pytest)
└── requirements.txt
```

## Instalação

```bash
cd residuos-dashboard
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Coloque os PDFs mensais na pasta `data/pdfs/`.

## Uso

### Processar os PDFs e gerar a base

```bash
python -m app.main
```

Em execuções seguintes, apenas PDFs novos (nunca processados) são lidos.
Para reprocessar tudo do zero:

```bash
python -m app.main --sem-incremental
```

O resultado é salvo em `data/output/`:

- `residuos.parquet` — base principal
- `residuos.csv` — versão CSV (compatível com Excel)
- `residuos.xlsx` — planilha com abas `residuos` e `erros_extracao`

### Dashboard

```bash
streamlit run app/dashboard/app.py
```

### Testes

```bash
python -m pytest tests -q
```

## Modelo de dados

| Campo            | Descrição                                  |
|------------------|--------------------------------------------|
| `id_registro`    | Identificador único (arquivo + data + ticket) |
| `data_coleta`    | Data da coleta (ISO 8601)                  |
| `tipo_residuo`   | Categoria padronizada do resíduo           |
| `quantidade`     | Quantidade coletada (float)                |
| `unidade_medida` | Unidade (`KG`, `T` ou `EQ`)                |
| `valor_total`    | Valor do serviço (quando disponível)       |
| `destinacao`     | Destinador/responsável                      |
| `numero_ticket`  | Número do ticket/movimento                 |
| `numero_mtr`     | Número do MTR                              |
| `mtr_sinir`      | MTR SINIR (quando disponível)              |
| `arquivo_origem` | PDF de origem                              |
| `pagina_origem`  | Página do PDF                              |
| `formato`        | Formato do PDF (`A` ou `B`)                |
| `observacao`     | Nota de validação (se houver)              |
