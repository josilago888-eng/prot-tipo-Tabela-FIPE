from typing import Dict, List, Optional

import requests
import streamlit as st

from src.services import fipe_api
from src.utils.formatting import filter_options, format_summary


@st.cache_data(ttl=3600)
def load_reference_tables() -> List[Dict[str, str]]:
    return fipe_api.get_reference_tables()


@st.cache_data(ttl=3600)
def load_brands() -> List[Dict[str, str]]:
    return fipe_api.get_brands()


@st.cache_data(ttl=3600)
def load_models(brand_code: str) -> List[Dict[str, str]]:
    return fipe_api.get_models(brand_code)


@st.cache_data(ttl=3600)
def load_years(brand_code: str, model_code: str) -> List[Dict[str, str]]:
    return fipe_api.get_years(brand_code, model_code)


def build_options(items: List[Dict[str, str]]) -> List[Dict[str, str]]:
    return [{"label": item["nome"], "value": item["codigo"]} for item in items]


def build_table_options(items: List[Dict[str, str]]) -> List[Dict[str, str]]:
    return [{"label": item["mes"], "value": str(item["codigo"])} for item in items]


def select_with_placeholder(
    label: str,
    options: List[Dict[str, str]],
    placeholder: str,
    key: str,
) -> Optional[Dict[str, str]]:
    return st.selectbox(
        label,
        [None] + options,
        format_func=lambda opt: placeholder if opt is None else opt["label"],
        key=key,
    )


def render_app() -> None:
    st.markdown(
        """
        <style>
        .fipe-shell {
            background: #f4f6f8;
            border-radius: 12px;
            padding: 18px 20px 26px;
            border: 1px solid #e0e6ea;
        }

        .fipe-header {
            display: flex;
            align-items: center;
            gap: 12px;
            color: #22303a;
            font-weight: 700;
            font-size: 1.05rem;
            letter-spacing: 0.02em;
            text-transform: uppercase;
        }

        .fipe-header span {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 34px;
            height: 34px;
            border-radius: 8px;
            background: #dbe7ef;
            font-size: 1.1rem;
        }

        .fipe-note {
            margin-top: 12px;
            color: #394956;
        }

        .fipe-divider {
            height: 1px;
            background: #d6dde3;
            margin: 18px 0;
        }

        .step-row {
            display: grid;
            grid-template-columns: 38px 1fr;
            align-items: center;
            gap: 10px;
            margin-bottom: 12px;
        }

        .step-badge {
            width: 30px;
            height: 30px;
            border-radius: 999px;
            background: #dbe7ef;
            color: #22303a;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
        }

        .car-loading {
            display: inline-flex;
            align-items: center;
            gap: 0.6rem;
        }

        .car-loading img {
            height: 36px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="fipe-shell">
            <div class="fipe-header">
                <span>🚗</span>
                <div>Consulta de carros e utilitarios pequenos</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write(
        "Escolha mes/ano, marca, modelo e ano modelo para consultar o valor FIPE."
    )

    try:
        tables = build_table_options(load_reference_tables())
    except requests.RequestException:
        tables = []
        st.warning("Nao foi possivel carregar a tabela de referencia. Usando a vigente.")

    try:
        brands = build_options(load_brands())
    except requests.RequestException:
        st.error("Falha ao carregar marcas da API da FIPE.")
        return

    tabs = st.tabs(["Pesquisa comum", "Pesquisa por codigo FIPE"])

    with tabs[0]:
        st.subheader("Pesquisa comum")
        st.markdown(
            """
            <div class="fipe-note">
                Sua pesquisa sera realizada de acordo com o seguinte mes e ano de referencia:
            </div>
            """,
            unsafe_allow_html=True,
        )
        table_selection = select_with_placeholder(
            "Mes/ano (tabela de referencia)",
            tables,
            "Escolha mes/ano",
            key="table",
        )

        st.markdown("<div class='fipe-divider'></div>", unsafe_allow_html=True)
        st.write(
            "Informe primeiro a marca do veiculo e depois o modelo e o ano modelo."
        )

        model_selection: Optional[Dict[str, str]] = None
        year_selection: Optional[Dict[str, str]] = None

        st.markdown(
            "<div class='step-row'><div class='step-badge'>1</div><div>",
            unsafe_allow_html=True,
        )
        brand_query = st.text_input("Buscar marca", key="brand_query")
        filtered_brands = filter_options(brands, brand_query)
        brand_selection = select_with_placeholder(
            "Marca do veiculo",
            filtered_brands,
            "Selecione a marca",
            key="brand",
        )
        st.markdown("</div></div>", unsafe_allow_html=True)

        st.markdown(
            "<div class='step-row'><div class='step-badge'>2</div><div>",
            unsafe_allow_html=True,
        )
        model_query = st.text_input("Buscar modelo", key="model_query")
        if brand_selection:
            try:
                models = build_options(load_models(brand_selection["value"]))
            except requests.RequestException:
                st.error("Falha ao carregar modelos para a marca selecionada.")
                return
            filtered_models = filter_options(models, model_query)
            model_selection = select_with_placeholder(
                "Modelo do veiculo",
                filtered_models,
                "Selecione o modelo",
                key="model",
            )
        else:
            st.info("Selecione a marca para liberar os modelos.")
        st.markdown("</div></div>", unsafe_allow_html=True)

        st.markdown(
            "<div class='step-row'><div class='step-badge'>3</div><div>",
            unsafe_allow_html=True,
        )
        if brand_selection and model_selection:
            try:
                years = build_options(
                    load_years(brand_selection["value"], model_selection["value"])
                )
            except requests.RequestException:
                st.error("Falha ao carregar anos do modelo selecionado.")
                return
            year_selection = select_with_placeholder(
                "Ano modelo",
                years,
                "Selecione o ano",
                key="year",
            )
        else:
            st.info("Selecione a marca e o modelo para liberar os anos.")
        st.markdown("</div></div>", unsafe_allow_html=True)

        selections = {
            "table": table_selection["label"] if table_selection else None,
            "brand": brand_selection["label"] if brand_selection else None,
            "model": model_selection["label"] if model_selection else None,
            "year": year_selection["label"] if year_selection else None,
        }

        selection_key = (
            table_selection["value"] if table_selection else None,
            brand_selection["value"] if brand_selection else None,
            model_selection["value"] if model_selection else None,
            year_selection["value"] if year_selection else None,
        )

        st.subheader("Resumo da selecao")
        summary_col, price_col = st.columns([2, 1])

        with summary_col:
            st.text_area(
                "Selecao atual",
                value=format_summary(selections),
                height=140,
            )

        with price_col:
            can_query = brand_selection and model_selection and year_selection
            if st.button("Consultar 🚗", disabled=not can_query, use_container_width=True):
                loading = st.empty()
                loading.markdown(
                    """
                    <div class='car-loading'>
                        <img src='https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjExZmMxd25oZWQxYXd6MjM1YmlvN2lwYTdzNXRqdHhydmxvZHl3N2pmdyZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/cM2xsGyIIzDXlMXG3v/giphy.gif' alt='Carro pesquisando'>
                        <span>Pesquisando...</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                try:
                    price = fipe_api.get_price(
                        brand_selection["value"],
                        model_selection["value"],
                        year_selection["value"],
                        table_selection["value"] if table_selection else None,
                    )
                except requests.RequestException:
                    loading.empty()
                    st.error("Nao foi possivel consultar o valor da FIPE.")
                    return

                loading.empty()
                st.session_state["price"] = price
                st.session_state["price_key"] = selection_key

            stored_price = st.session_state.get("price")
            stored_key = st.session_state.get("price_key")

            if stored_price and stored_key == selection_key:
                st.metric("Valor FIPE (referencia)", stored_price.get("Valor", "-"))
                st.caption(
                    f"Codigo FIPE: {stored_price.get('CodigoFipe', '-')} | "
                    f"Combustivel: {stored_price.get('Combustivel', '-')}")
            elif can_query:
                st.info("Clique em Consultar para ver o valor.")
            else:
                st.info("Preencha todos os filtros para consultar o valor.")

    with tabs[1]:
        st.subheader("Pesquisa por codigo FIPE")
        st.info("Em breve. Esta aba e apenas demonstrativa no prototipo.")


