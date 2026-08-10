# Fase 2 — Modelo de Dados

Base consolidada (granularidade: **1 linha = 1 coleta com destino registrado**).

## Dicionário de dados

| Campo | Tipo | Origem | Descrição |
|---|---|---|---|
| `id_registro` | string | gerado | Identificador único do registro |
| `arquivo_origem` | string | PDF | Nome do arquivo PDF de origem |
| `pagina_origem` | int | PDF | Página do PDF onde o registro foi extraído |
| `formato` | string | detector | Formato do PDF (`A` certificado / `B` relatório) |
| `periodo` | date (início) | PDF | Período de faturamento (início) |
| `data_coleta` | date | PDF | Data da coleta |
| `cliente` | string | PDF | Cliente contratante |
| `cnpj` | string | PDF | CNPJ do gerador (quando presente) |
| `contrato` | string | PDF | Número do contrato |
| `id_fechamento` | string | PDF | ID de fechamento do faturamento (formato A) |
| `endereco` | string | PDF | Endereço da coleta |
| `codigo_item` | string | PDF | Código do item de faturamento (ex.: 4011) |
| `descricao_item` | string | PDF | Descrição do item (ex.: LOCACAO CONTEINER 700L) |
| `tipo_residuo` | string | padronizado | Tipo de resíduo normalizado |
| `quantidade` | decimal | PDF | Quantidade coletada na unidade informada |
| `unidade_medida` | string | padronizado | Unidade (`EQ`, `KG`, `T`) |
| `valor_unitario` | decimal | PDF | Valor unitário do resíduo (R$) |
| `valor_total` | decimal | PDF | Valor total da linha de resíduo (R$) |
| `quantidade_servico` | decimal | PDF | Quantidade do serviço/transporte (ex.: nº de coletas) |
| `valor_unitario_servico` | decimal | PDF | Valor unitário do serviço (R$) |
| `valor_total_servico` | decimal | PDF | Valor total do serviço (R$) |
| `transportador` | string | padronizado | Empresa responsável pelo transporte |
| `destinacao` | string | padronizado | Destinação final do resíduo |
| `numero_ticket` | string | PDF | Número do ticket de serviço |
| `numero_mtr` | string | PDF | Número do MTR |
| `mtr_sinir` | string | PDF | MTR SINIR / MTR-e |
| `status` | string | PDF | Status da coleta |
| `observacao` | string | gerado | Observações / alertas de validação |
| `data_processamento` | datetime | gerado | Data/hora do processamento |

## Padronizações definidas

### Tipos de resíduo (alias -> canônico)

| Canônico | Aliases |
|---|---|
| `ORGANICOS E REJEITOS` | ORGANICOS E REJEITOS, ORGÂNICOS, REJEITOS |
| `PAPEL E PAPELAO` | PAPEL/PAPELAO, PAPEL, PAPELÃO, PAPELAO |
| `PLASTICO MISTO` | PLASTICO MISTO, PLÁSTICO, PLASTICO |

### Unidades de medida

| Canônico | Aliases | Fator p/ base (kg) |
|---|---|---|
| `KG` | KG, KG., kg, quilograma | 1 |
| `T` | T, TON, TONELADA | 1000 |
| `EQ` | EQ, EQUIP, EQUIPAMENTO, UN | 1 (não é massa) |

### Transportador / destinação

| Canônico | Aliases |
|---|---|
| `ARS COLETA DE RESIDUOS` | ARS COLETA DE RESIDUOS LTDA, ARS |
| `ARES DO PARANA` | ARES DO PARANA - COLETA DE RESIDUOS LTDA |
| `ESTRE AMBIENTAL` | ESTRE AMBIENTAL S.A, ESTRE |
| `TCI AMBIENTAL` | TCI Ambiental - TCI Sistemas Integrados ltda. |

## Regras de negócio

1. `data_coleta` obrigatória — registros sem data são marcados para revisão.
2. `quantidade` e `unidade_medida` obrigatórias — vazios/negativos geram alerta.
3. Um registro é **válido** quando data, quantidade, unidade, tipo de resíduo e destinação são preenchidos.
4. Duplicidade detectada por chave composta: `arquivo_origem + numero_ticket + numero_mtr + data_coleta`.
5. Formatos A e B produzem o mesmo dicionário final de dados (granularidade de coleta).
