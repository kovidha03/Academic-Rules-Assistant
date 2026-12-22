import streamlit as st
from pypdf import PdfReader
from groq import Groq
import os

st.set_page_config(
    page_title="Academic Rules Assistant",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Academic Rules Assistant")
st.subheader("AI-Powered Academic Regulations Chatbot")