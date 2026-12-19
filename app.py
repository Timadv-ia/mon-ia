import re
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

try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except Exception:
    GROQ_API_KEY = ""

TON_EMAIL = "timotheegallato3004@gmail.com"
MODEL_NAME = "openai/gpt-oss-120b"

# --- FONCTION DE NETTOYAGE POUR LE FICHIER .TXT ---
def nettoyer_pour_txt(texte_md: str) -> str:
    """Enlève les symboles Markdown (**, ##, ---) pour un fichier .txt propre."""
    texte = texte_md
    texte = re.sub(r"^#{1,6}\s*", "", texte, flags=re.MULTILINE)
    texte = re.sub(r"\*\*(.*?)\*\*", r"\1", texte)
    texte = re.sub(r"\*(.*?)\*", r"\1", texte)
    texte = re.sub(r"`(.*?)`", r"\1", texte)
    texte = re.sub(r"^-{3,}$", "=" * 40, texte, flags=re.MULTILINE)
    texte = re.sub(r"\n{3,}", "\n\n", texte)
    return texte.strip()

# --- DESIGN PRO & MODERNE ---
st.markdown("""
<style>
    /* Fond global doux et lisible */
    .stApp {
        background: linear-gradient(180deg, #f4f6fb 0%, #ffffff 100%);
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 740px;
    }

    /* En-tête hero */
    .hero-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #ffffff;
        padding: 1.8rem 1.6rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.12);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(99, 102, 241, 0.25);
        color: #c7d2fe;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        margin-bottom: 0.7rem;
        letter-spacing: 0.03em;
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        margin: 0 0 0.4rem 0;
        line-height: 1.2;
        color: #ffffff;
    }
    .hero-sub {
        font-size: 0.96rem;
        color: #cbd5e1;
        margin: 0;
        line-height: 1.45;
    }

    /* Formulaire façon carte pro */
    div[data-testid="stForm"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1.4rem;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.05);
    }

    /* Bouton principal : bien visible et couleur qui claque */
    .stFormSubmitButton > button {
        width: 100%;
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        padding: 0.85rem 1.2rem !important;
        margin-top: 0.5rem !important;
        box-shadow: 0 6px 16px rgba(79, 70, 229, 0.35) !important;
        transition: all 0.2s ease !important;
    }
    .stFormSubmitButton > button:hover {
        background: linear-gradient(135deg, #4338ca 0%, #4f46e5 100%) !important;
        transform: translateY(-1px);
        box-shadow: 0 8px 20px rgba(79, 70, 229, 0.45) !important;
    }

    /* Bouton téléchargement discret mais propre */
    .stDownloadButton > button {
        width: 100%;
        background: #0f172a !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.7rem 1rem !important;
        margin-top: 0.8rem !important;
    }
    .stDownloadButton > button:hover {
        background: #1e293b !important;
    }

    /* Carte résultat */
    .result-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #4f46e5;
        border-radius: 14px;
        padding: 1.5rem 1.4rem;
        margin-top: 1.2rem;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
    }
</style>
""", unsafe_allow_html=True)

# --- COMPTEUR & ÉTAT ---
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

# --- EN-TÊTE ---
st.markdown("""
<div class="hero-box">
    <div class="hero-badge">⚡ OUTIL E-COMMERCE &amp; SEO</div>
    <div class="hero-title">Générateur de fiche produit haute conversion</div>
    <p class="hero-sub">Transforme quelques infos brutes en une fiche persuasive, structurée et prête à publier sur Shopify, Amazon ou WooCommerce.</p>
</div>
""", unsafe_allow_html=True)

# --- FORMULAIRE ---
with st.form("form_fiche", clear_on_submit=False):
    name = st.text_input(
        "Nom du produit",
        placeholder="Ex : Montre de sport étanche noire"
    )
    features = st.text_area(
        "Points forts & caractéristiques",
        placeholder="Ex : Étanche 50 m, bracelet silicone respirant, autonomie 14 jours, garantie 2 ans",
        height=115
    )
    col1, col2 = st.columns(2)
    with col1:
        ton = st.selectbox(
            "Ton de vente",
            ["Vendeur & persuasif", "Sobre & haut de gamme", "Technique & rassurant"]
        )
    with col2:
        cible = st.text_input(
            "Client cible (optionnel)",
            placeholder="Ex : sportifs, débutants…"
        )
    btn = st.form_submit_button("🚀 Générer ma fiche produit")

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

        cible_txt = cible.strip() if cible.strip() else "acheteurs en ligne exigeants"

        system_prompt = (
            "Tu es un copywriter e-commerce d'élite et expert SEO francophone. "
            "Ton seul objectif est de vendre le produit grâce à une écriture concrète, "
            "fluide, rassurante et orientée bénéfices client. "
            "Tu bannies totalement les clichés d'IA (pas de 'Découvrez', 'Révolutionnaire', 'Alliant style et confort', 'N'attendez plus'). "
            "Chaque phrase doit donner une raison réelle d'acheter."
        )

        user_prompt = f"""Rédige une fiche produit SEO ultra-vendeuse en français.
Produit : {name.strip()}
Points forts / infos : {features.strip()}
Client cible : {cible_txt}
Ton : {ton}

Respecte STRICTEMENT cette structure :
## [Titre SEO orienté clic et bénéfice — max 70 caractères]

**[Accroche directe de 2 phrases qui adresse un besoin concret et promet le résultat]**

### Ce qui fait la différence
- **[Bénéfice clé 1]** : preuve ou conséquence concrète au quotidien
- **[Bénéfice clé 2]** : preuve ou conséquence concrète au quotidien
- **[Bénéfice clé 3]** : preuve ou conséquence concrète au quotidien
- **[Bénéfice clé 4]** : preuve ou conséquence concrète au quotidien
- **[Bénéfice clé 5]** : preuve ou conséquence concrète au quotidien

### Pourquoi choisir ce produit ?
2 courts paragraphes rythmés qui rassurent l'acheteur et lèvent les objections courantes.

### Caractéristiques techniques
Liste claire reprenant uniquement les infos fournies (ne jamais inventer de chiffre ni de matière).

### Questions fréquentes (FAQ)
3 questions/réponses courtes qui débloquent l'achat (livraison/garantie uniquement si mentionnées, sinon usage/entretien/compatibilité).

### Passez à l'action
1 phrase de conclusion sobre et incitative orientée achat.

---
**Méta-description SEO (max 155 caractères) :** [texte prêt pour Google]"""

        with st.spinner("Rédaction de ta fiche haute conversion..."):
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
                    "temperature": 0.65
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

# --- AFFICHAGE & EXPORT PROPRE ---
if st.session_state["derniere_fiche"]:
    st.markdown('<div class="result-card">', unsafe_allow_html=True)
    st.markdown(st.session_state["derniere_fiche"])
    st.markdown('</div>', unsafe_allow_html=True)

    nom_fichier = "".join(
        c for c in st.session_state["dernier_nom"]
        if c.isalnum() or c in (" ", "-", "_")
    ).strip().replace(" ", "_") or "fiche_produit"

    fiche_propre_txt = nettoyer_pour_txt(st.session_state["derniere_fiche"])

    st.download_button(
        label="📥 Télécharger la fiche prête à lire (.txt propre)",
        data=fiche_propre_txt.encode("utf-8"),
        file_name=f"{nom_fichier}.txt",
        mime="text/plain"
    )

    with st.expander("📋 Copier le texte propre en 1 clic"):
        st.code(fiche_propre_txt, language=None)
