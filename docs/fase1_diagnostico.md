# Fase 1 — Diagnóstico dos PDFs

## Amostra analisada

12 PDFs mensais de coleta de resíduos (jun/2025 a mai/2026), cliente
`DBM CALL CENTER LTDA`, gerador de resíduos, fornecidos pela
`ARS COLETA DE RESIDUOS LTDA`.

| Período | Páginas | Formato | Conteúdo |
|---|---|---|---|
| 01/06/2025 a 30/06/2025 | 3 | B — Rel. de Serviço (SATOM) | 1 contrato |
| 01/07/2025 a 31/07/2025 | 3 | B — Rel. de Serviço (SATOM) | 3 contratos |
| 01/08/2025 a 31/08/2025 | 3 | B — Rel. de Serviço (SATOM) | contratos |
| 01/09/2025 a 30/09/2025 | 3 | B — Rel. de Serviço (SATOM) | contratos |
| 01/10/2025 a 31/10/2025 | 2 | A — Certificado de Destinação | 3 itens |
| 01/11/2025 a 30/11/2025 | 2 | A — Certificado de Destinação | 3 itens |
| 01/12/2025 a 31/12/2025 | 2 | A — Certificado de Destinação | 3 itens |
| 01/01/2026 a 31/01/2026 | 2 | A — Certificado de Destinação | 1 item |
| 01/02/2026 a 28/02/2026 | 2 | A — Certificado de Destinação | 1 item |
| 01/03/2026 a 31/03/2026 | 2 | A — Certificado de Destinação | 1 item |
| 01/04/2026 a 30/04/2026 | 2 | A — Certificado de Destinação | 1 item |
| 01/05/2026 a 31/05/2026 | 2 | A — Certificado de Destinação | 1 item |

## Conclusões

1. **Há 2 modelos de PDF distintos**, mas com os mesmos dados subjacentes:
   - **Formato A — "Certificado de Destinação de Resíduos"** (out/2025 em diante): tabelas com
     `Nr.Ticket`, `Nr.MTR`, `MTR SINIR`, `Data`, `Destinação`, quantidades e valores por item de
     faturamento.
   - **Formato B — "Rel. de Serviço"** (SATOM/TCI, até set/2025): contratos com cabeçalho
     próprio, linhas de serviço + destinação, `Num. MTR-e`, status, horários e valores.
2. Todos os PDFs possuem **texto selecionável** (sem necessidade de OCR).
3. As informações estão em **tabelas** bem estruturadas; extração textual é suficiente.
4. **Unidades de medida observadas:** `EQ` (equipamento), `KG` (quilograma); `T` aparece em cabeçalhos.
5. **Tipos de resíduo observados:** `ORGÂNICOS E REJEITOS`, `PAPEL/PAPELÃO`, `PLÁSTICO MISTO`.
6. **Destinadores/transportadores:** `ESTRE AMBIENTAL S.A` e `ARES DO PARANA - COLETA DE RESIDUOS LTDA`.
7. Páginas com totais e rodapés devem ser ignoradas na extração das linhas.
8. Formato B possui pares de linhas (serviço + destinação) que devem ser **agrupados** em um único registro.

## Campos disponíveis (interseção dos dois formatos)

`Data da coleta`, `Nº do documento/ticket`, `MTR`, `MTR-e/SINIR`, `Tipo de resíduo`,
`Quantidade`, `Unidade`, `Valor unitário`, `Valor total`, `Destinação`, `Transportador`,
`Cliente`, `Contrato`, `Endereço`, `Período`, `Status`.
