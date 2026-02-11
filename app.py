import streamlit as st

from src.ui.components import render_app


st.set_page_config(page_title="Consulta Tabela FIPE", page_icon="🚗", layout="wide")

render_app()

