import streamlit as st
import requests
import smtplib
from email.mime.text import MIMEText

# --- CONFIGURATION ---
st.set_page_config(
    page_title="Générateur Fiche Produit SEO",
    page_icon="🛍️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Sécurité : évite un crash si la clé manque ou met un instant à charger
try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except Exception:
    GROQ_API_KEY = ""

TON_EMAIL = "timotheegallato3004@gmail.com"
MODEL_NAME = "openai/gpt-oss-120b"  # Modèle actif et gratuit sur ton compte Groq

# --- STYLE MOBILE-FIRST ---
st.markdown("""
<style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 720px;
    }
    h1 {
        font-size: 1.7rem !important;
        line-height: 1.2 !important;
        margin-bottom: 0.4rem !important;
    }
    .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.65rem 1rem;
    }
    .fiche-box {
        background-color: #f8f9fb;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 1.2rem;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# --- COMPTEUR & ALERTE ---
if "count" not in st.session_state:
    st.session_state["count"] = 0
if "derniere_fiche" not in st.session_state:
    st.session_state["derniere_fiche"] = ""
if "dernier_nom" not in st.session_state:
    st.session_state["dernier_nom"] = ""

def envoyer_mail(nb_utilisateurs):
    try:
        msg = MIMEText(f"Alerte Business ! Ton outil a atteint {nb_utilisateurs} utilisations.")
        msg["Subject"] = "Ton outil IA gagne du trafic !"
        msg["From"] = TON_EMAIL
        msg["To"] = TON_EMAIL
        server = smtplib.SMTP("smtp.mailtrap.io", 2525, timeout=5)
        server.close()
    except Exception:
        pass

# --- INTERFACE ---
st.title("🛍️ Générateur de fiche produit SEO")
st.caption("Crée une fiche produit structurée et prête à publier sur Shopify, Amazon ou WooCommerce.")

with st.form("form_fiche", clear_on_submit=False):
    name = st.text_input("Nom du produit", placeholder="Ex : Montre de sport étanche noire")
    features = st.text_area(
        "Points forts & caractéristiques",
        placeholder="Ex : Étanche 50 m, bracelet silicone respirant, autonomie 14 jours, garantie 2 ans",
        height=110
    )
    ton = st.selectbox(
        "Ton souhaité",
        ["Vendeur & persuasif", "Sobre & haut de gamme", "Technique & factuel"]
    )
    btn = st.form_submit_button("✨ Générer ma fiche produit")

# --- GÉNÉRATION ---
if btn:
    if not GROQ_API_KEY:
        st.error("Clé API Groq introuvable dans les Secrets Streamlit.")
    elif not name.strip() or not features.strip():
        st.warning("Remplis le nom du produit et au moins un point fort avant de lancer.")
    else:
        st.session_state["count"] += 1
        if st.session_state["count"] == 20:
            envoyer_mail(20)

        system_prompt = (
            "Tu es un expert en copywriting e-commerce et SEO francophone. "
            "Tu rédiges des fiches produits claires, crédibles, sans blabla inutile, "
            "sans phrases creuses ni clichés d'IA. "
            "Tu utilises un format Markdown propre et prêt à copier-coller sur une boutique en ligne."
        )

        user_prompt = f"""Rédige une fiche produit SEO complète en français.
Produit : {name.strip()}
Points forts / infos : {features.strip()}
Ton : {ton}

Respecte STRICTEMENT cette structure :
## [Titre SEO accrocheur - max 70 caractères]

**[Accroche courte de 2 phrases orientée bénéfice client]**

### Pourquoi vous allez l'adorer
- **Bénéfice 1** : explication concrète
- **Bénéfice 2** : explication concrète
- **Bénéfice 3** : explication concrète
- **Bénéfice 4** : explication concrète
- **Bénéfice 5** : explication concrète

### Description détaillée
2 courts paragraphes fluides et convaincants (pas de pavé).

### Caractéristiques techniques
Tableau ou liste propre reprenant uniquement les infos fournies (ne rien inventer).

### Questions fréquentes (FAQ)
3 questions/réponses courtes utiles avant achat.

---
**Méta-description SEO (max 155 caractères) :** [texte prêt pour Google]"""

        with st.spinner("Rédaction de ta fiche en cours..."):
            try:
                url = "https://api.groq.com/openai/v1/chat/completions"
                headers = {
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": MODEL_NAME,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.6
                }
                res = requests.post(url, json=payload, headers=headers, timeout=30)

                if res.status_code != 200:
                    st.error(f"Erreur temporaire du service IA (code {res.status_code}). Réessaie dans quelques secondes.")
                else:
                    data = res.json()
                    if "choices" in data and len(data["choices"]) > 0:
                        fiche = data["choices"][0]["message"]["content"]
                        st.session_state["derniere_fiche"] = fiche
                        st.session_state["dernier_nom"] = name.strip()
                    else:
                        st.error("Réponse invalide reçue de l'IA. Réessaie.")
            except requests.exceptions.Timeout:
                st.error("Le délai d'attente est dépassé. Clique à nouveau sur Générer.")
            except Exception as e:
                st.error(f"Impossible de joindre le service pour le moment : {e}")

# --- AFFICHAGE & EXPORT SÛR ---
if st.session_state["derniere_fiche"]:
    st.success("Fiche prête !")
    st.markdown(st.session_state["derniere_fiche"])

    nom_fichier = "".join(c for c in st.session_state["dernier_nom"] if c.isalnum() or c in (" ", "-", "_")).strip().replace(" ", "_") or "fiche_produit"

    st.download_button(
        label="📥 Télécharger en fichier texte (.txt - sans alerte navigateur)",
        data=st.session_state["derniere_fiche"].encode("utf-8"),
        file_name=f"{nom_fichier}.txt",
        mime="text/plain"
    )

    with st.expander("📋 Afficher le texte brut pour copier en 1 clic"):
        st.code(st.session_state["derniere_fiche"], language="markdown")
