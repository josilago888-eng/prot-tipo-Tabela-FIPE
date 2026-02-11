# prot-tipo-Tabela-FIPE

## Objetivo do prototipo
Aplicacao Streamlit para consultar valores da Tabela FIPE (veiculos do tipo carros), com fluxo guiado por selecoes e cache das chamadas a API.

## Logica utilizada no prototipo
- Entrada principal em `app.py`, que apenas configura a pagina e chama `render_app()`.
- Camada de servico em `src/services/fipe_api.py` centraliza todas as requisicoes HTTP para a API publica (Parallelum), com timeout e tratamento de erro via `raise_for_status()`.
- Camada de UI em `src/ui/components.py` organiza o fluxo da tela, cacheia listas basicas (tabelas, marcas, modelos e anos) com `@st.cache_data` e coordena o estado da consulta.
- Utilitarios em `src/utils/formatting.py` filtram opcoes por texto digitado e montam o resumo da selecao.

## Fluxo da consulta (aba "Pesquisa comum")
1. Carrega tabelas de referencia, marcas, modelos e anos conforme selecao do usuario.
2. Seleciona mes/ano (tabela de referencia), marca, modelo e ano modelo em passos.
3. Habilita o botao de consulta somente quando marca, modelo e ano foram informados.
4. Chama `get_price()` para buscar o valor FIPE com a tabela de referencia opcional.
5. Exibe o valor, codigo FIPE e combustivel, mantendo o resultado no `st.session_state` enquanto a selecao nao mudar.

## Decisoes e comportamento
- Cache de 1 hora para listas, reduzindo repeticao de requisicoes.
- Se a tabela de referencia falhar, a consulta usa a vigente como fallback.
- Se marcas/modelos/anos falharem, a UI exibe erro e interrompe o fluxo.
- A aba "Pesquisa por codigo FIPE" e apenas demonstrativa no prototipo.

## Como executar
```bash
pip install -r requirements.txt
streamlit run app.py
```
