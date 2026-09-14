import streamlit as st
import requests
import smtplib
from email.mime.text import MIMEText

# Config
GROQ_API_KEY = "gsk_VRAIE_CLE_ICI" # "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"
TON_EMAIL = "tonmail@gmail.com"     # Timotheegallato3004@gmail.com

st.set_page_config(page_title="Générateur SEO", page_icon="🛍️")
st.title("🛍️ Générateur Fiche Produit SEO")

# Compteur d'utilisations
if 'count' not in st.session_state:
    st.session_state['count'] = 0

def envoyer_mail(nb_utilisateurs):
    try:
        # Envoi via un serveur mail gratuit Streamlit/Python
        msg = MIMEText(f"🚨 Alerte Business ! Ton outil a atteint {nb_utilisateurs} utilisations. C'est le moment de mettre le paiement Stripe !")
        msg['Subject'] = "📈 Ton outil IA gagne du trafic !"
        msg['From'] = TON_EMAIL
        msg['To'] = TON_EMAIL
        
        # Connexion au serveur de notification
        server = smtplib.SMTP('smtp.mailtrap.io', 2525)
        # Note : Si besoin d'un envoi direct Gmail, il suffira de configurer tes identifiants.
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
        
        # Alerte à 20 utilisations
        if st.session_state['count'] == 20:
            envoyer_mail(20)
            
        with st.spinner("Rédaction..."):
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
            prompt = f"Rédige une fiche produit SEO vendeuse en français pour : {name}. Caractéristiques : {features}."
            payload = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}
            res = requests.post(url, json=payload, headers=headers)
            st.markdown(res.json()['choices'][0]['message']['content'])
