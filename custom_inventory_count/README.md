# Módulo de Contagem de Inventário Customizado (custom_inventory_count)

## Visão Geral

Este módulo aprimora e customiza o processo de contagem de inventário no Odoo 18 para atender a necessidades operacionais específicas de empresas que não mantêm seus saldos nativos no Odoo. Ele possibilita que Operadores Logísticos utilizem a aplicação como um WMS overlay, mesmo que não seja o ERP padrão.

O módulo introduz um fluxo de trabalho detalhado para contagens cíclicas, inventários completos e ferramentas analíticas para importação e conciliação de snapshots de estoque (posição de estoque externa).

## Funcionalidades Principais

### 1. Processo de Contagem de Inventário
- **Estrutura Hierárquica:** Organiza as contagens em **Lotes de Inventário (`inventory.batch`)** que contêm múltiplas **Sessões de Contagem (`inventory.count.session`)**.
- **Múltiplos Conferentes:** Permite que múltiplos conferentes registrem suas contagens (`inventory.count.checker.line`) para o mesmo item/endereço simultaneamente.
- **Cálculo de Divergências:** Calcula automaticamente as divergências entre o estoque esperado (Snapshot) e as contagens finais.
- **Visualização de Imagem:** Exibe a foto do produto na tela de contagem para minimizar erros de identificação.
- **Status por Usuário:** O conferente pode visualizar facilmente quais itens ele já contou.
- **Exportação:** Permite a exportação dos resultados da contagem em formato CSV.

### 2. Gestão de Posição de Estoque (Snapshot)
- **Importação via Wizard:** Interface para importar planilhas Excel (`.xlsx`) contendo o snapshot completo da posição de estoque.
- **Modelo Dedicado:** Os dados importados são armazenados em `custom_inventory_count.snapshot_line`, isolados do estoque nativo (`stock.quant`) para evitar conflitos contábeis.
- **Limpeza de Dados:** Opção para limpar snapshots anteriores antes de nova importação.
- **Campos Calculados:**
  - **Total de Unidades:** Baseado em Paletes x Lastro x Altura ou configuração de produto.
  - **Data Veto:** Cálculo automático baseado na Data de Produção + Dias de Veto.

### 3. Relatórios Gerenciais e Analíticos
O módulo inclui Views SQL otimizadas para análise de armazém:
- **Análise de Capacidade:** Relatório comparativo entre capacidade física do local vs. ocupação atual.
- **Detalhe de Ocupação:** Visão granular da ocupação por tipo de palete e produto.

## Estrutura do Módulo (Extensões e Modelos)

### Extensões de Modelos Nativos
- **`product.template`**:
    - `units_per_pallet`: Unidades por palete.
    - `veto_days`: Dias para bloqueio (veto).
    - `sku`: Código SKU do cliente (não obrigatório).
- **`stock.location`**:
    - `is_a_dock`: Campo booleano para identificar se o local é uma Doca de expedição/recebimento.

### Modelos Customizados
- `inventory.batch`: Agrupador principal de sessões.
- `inventory.count.session`: Sessão de contagem.
- `inventory.count.line`: Linha de contagem consolidada.
- `inventory.count.checker.line`: Apontamento individual do conferente.
- `custom_inventory_count.snapshot_line`: Tabela espelho do estoque importado.

## Instalação e Dependências

### Bibliotecas Python Externas
Este módulo depende de bibliotecas que **não** vêm instaladas no Odoo padrão:
- `pandas` (Para manipulação de dados e leitura de Excel)
- `openpyxl` (Engine para leitura de .xlsx)

### Como Instalar (Ambiente Docker / Odoo 18)
Devido às restrições do PEP 668 em sistemas modernos (Ubuntu 24.04+), não é recomendado usar `pip install` direto no container. Utilize um `Dockerfile` customizado:

**1. Crie um arquivo `Dockerfile` na raiz do projeto:**
```dockerfile
FROM odoo:18.0

USER root

# Instalação de dependências com a flag --break-system-packages (necessário para Debian 12+)
RUN pip3 install pandas openpyxl --break-system-packages

USER odoo