
import streamlit as st
from utils import render_ticker_page

st.set_page_config(page_title="NVDA Analysis", layout="wide")
render_ticker_page("NVDA")
