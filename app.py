import streamlit as st
import requests

# ⚠️ REMPLACE UNIQUEMENT gsk_... PAR TA VRAIE CLÉ COPIÉE À L'ÉTAPE 1
GROQ_API_KEY = "gsk_VRAIE_CLE_ICI"

st.set_page_config(page_title="Générateur SEO", page_icon="🛍️")
st.title("🛍️ Générateur Fiche Produit SEO")

with st.form("form"):
    name = st.text_input("Nom du produit")
    features = st.text_area("Points forts")
    btn = st.form_submit_button("✨ Générer la fiche")

if btn:
    if name and features:
        with st.spinner("Rédaction..."):
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
            prompt = f"Rédige une fiche produit SEO vendeuse en français pour : {name}. Caractéristiques : {features}."
            payload = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}
            res = requests.post(url, json=payload, headers=headers)
            st.markdown(res.json()['choices'][0]['message']['content'])
