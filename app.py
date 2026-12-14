import streamlit as st
import requests
import smtplib
from email.mime.text import MIMEText

# Config
GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
TON_EMAIL = "timotheegallato3004@gmail.com"

st.set_page_config(page_title="Générateur SEO", page_icon="🛍️")
st.title("🛍️ Générateur Fiche Produit SEO")

# Compteur d'utilisations
if 'count' not in st.session_state:
    st.session_state['count'] = 0

def envoyer_mail(nb_utilisateurs):
    try:
        msg = MIMEText(f"Alerte Business ! Ton outil a atteint {nb_utilisateurs} utilisations, c'est le moment de mettre le paiement Stripe !")
        msg['Subject'] = "Ton outil IA gagne du trafic !"
        msg['From'] = TON_EMAIL
        msg['To'] = TON_EMAIL
        server = smtplib.SMTP('smtp.mailtrap.io', 2525)
        server.close()
    except Exception:
        pass

with st.form("form"):
    name = st.text_input("Nom du produit")
    features = st.text_area("Points forts")
    btn = st.form_submit_button("✨ Générer la fiche")

if btn:
    if name and features:
        st.session_state['count'] += 1

        if st.session_state['count'] == 20:
            envoyer_mail(20)

        with st.spinner("Rédaction..."):
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
            prompt = f"Rédige une fiche produit SEO vendeuse en français pour : {name}, caractéristiques : {features}."
            payload = {"model": "llama-3.1-8b-instant", "messages": [{"role": "user", "content": prompt}]}
            res = requests.post(url, json=payload, headers=headers)
            data = res.json()
            if "choices" in data:
                st.markdown(data['choices'][0]['message']['content'])
            else:
                st.error(data)
    else:
        st.warning("Remplis bien les deux cases avant de cliquer.")
