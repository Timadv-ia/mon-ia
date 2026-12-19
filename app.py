import re
import streamlit as st
import requests
import smtplib
from email.mime.text import MIMEText

# --- CONFIGURATION ---
st.set_page_config(
    page_title="Générateur Fiche Produit SEO",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed"
)

try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except Exception:
    GROQ_API_KEY = ""

TON_EMAIL = "timotheegallato3004@gmail.com"
MODEL_NAME = "openai/gpt-oss-120b"

# --- NETTOYAGE POUR EXPORT .TXT PROPRE ---
def nettoyer_pour_txt(texte_md: str) -> str:
    texte = texte_md
    texte = re.sub(r"^#{1,6}\s*", "", texte, flags=re.MULTILINE)
    texte = re.sub(r"\*\*(.*?)\*\*", r"\1", texte)
    texte = re.sub(r"\*(.*?)\*", r"\1", texte)
    texte = re.sub(r"`(.*?)`", r"\1", texte)
    texte = re.sub(r"^-{3,}$", "=" * 40, texte, flags=re.MULTILINE)
    texte = re.sub(r"\n{3,}", "\n\n", texte)
    return texte.strip()

# --- DESIGN SAAS PREMIUM ---
st.markdown("""
<style>
    /* Rendre la barre blanche du haut transparente pour supprimer la coupure */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 0px !important;
    }
    /* Cacher le menu et la barre d'outils en haut pour un look 100% site pro */
    #MainMenu, footer, div[data-testid="stToolbar"] {
        visibility: hidden !important;
    }

    /* Fond global travaillé */
    .stApp {
        background:
            radial-gradient(circle at 15% 0%, rgba(99, 102, 241, 0.14) 0%, transparent 45%),
            radial-gradient(circle at 85% 5%, rgba(14, 165, 233, 0.10) 0%, transparent 40%),
            #0f172a;
        color: #f8fafc;
    }
    .block-container {
        padding-top: 3rem !important;
        padding-bottom: 3.5rem;
        max-width: 720px;
    }

    /* En-tête épuré */
    .badge-top {
        display: inline-block;
        background: rgba(99, 102, 241, 0.18);
        border: 1px solid rgba(129, 140, 248, 0.35);
        color: #c7d2fe;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.28rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.85rem;
        letter-spacing: 0.04em;
    }
    .main-title {
        font-size: 2rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.15;
        margin: 0 0 0.55rem 0;
        letter-spacing: -0.02em;
    }
    .main-sub {
        font-size: 1rem;
        color: #94a3b8;
        margin: 0 0 1.1rem 0;
        line-height: 1.5;
    }
    .pills-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.6rem;
        margin-bottom: 1.4rem;
    }
    .pill-item {
        font-size: 0.8rem;
        color: #cbd5e1;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 8px;
        padding: 0.3rem 0.65rem;
    }

    /* Carte formulaire élégante */
    div[data-testid="stForm"] {
        background: #1e293b;
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 16px;
        padding: 1.5rem 1.4rem;
        box-shadow: 0 14px 35px rgba(0, 0, 0, 0.30);
    }

    /* Labels bien lisibles */
    div[data-testid="stForm"] label,
    div[data-testid="stForm"] .stMarkdown p {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
    }

    /* Champs de saisie + exemples (placeholders) BIEN VISIBLES */
    div[data-testid="stForm"] input,
    div[data-testid="stForm"] textarea {
        background-color: #0f172a !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }
    div[data-testid="stForm"] input::placeholder,
    div[data-testid="stForm"] textarea::placeholder {
        color: #94a3b8 !important;
        opacity: 1 !important;
    }
    div[data-testid="stForm"] input:focus,
    div[data-testid="stForm"] textarea:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.25) !important;
    }

    /* Bouton principal indigo électrique */
    .stFormSubmitButton > button {
        width: 100%;
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        padding: 0.85rem 1.2rem !important;
        margin-top: 0.6rem !important;
        box-shadow: 0 8px 22px rgba(99, 102, 241, 0.40) !important;
        transition: all 0.18s ease !important;
    }
    .stFormSubmitButton > button:hover {
        background: linear-gradient(135deg, #818cf8 0%, #6366f1 100%) !important;
        transform: translateY(-1px);
    }

    /* Conteneur natif de résultat */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #1e293b !important;
        border: 1px solid rgba(129, 140, 248, 0.35) !important;
        border-radius: 16px !important;
        padding: 0.4rem 0.6rem !important;
        margin-top: 1.2rem !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] p,
    div[data-testid="stVerticalBlockBorderWrapper"] li,
    div[data-testid="stVerticalBlockBorderWrapper"] h1,
    div[data-testid="stVerticalBlockBorderWrapper"] h2,
    div[data-testid="stVerticalBlockBorderWrapper"] h3 {
        color: #f1f5f9 !important;
    }

    /* Bouton téléchargement */
    .stDownloadButton > button {
        width: 100%;
        background: #10b981 !important;
        color: #022c22 !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.72rem 1rem !important;
        margin-top: 0.8rem !important;
    }
    .stDownloadButton > button:hover {
        background: #34d399 !important;
    }

    /* Pied de page discret */
    .footer-note {
        text-align: center;
        color: #64748b;
        font-size: 0.8rem;
        margin-top: 2.2rem;
    }
</style>
""", unsafe_allow_html=True)

# --- ÉTAT ---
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

# --- EN-TÊTE ÉPURÉ ---
st.markdown("""
<div class="badge-top">⚡ IA E-COMMERCE &amp; SEO</div>
<div class="main-title">Transformez un simple produit en fiche qui vend.</div>
<p class="main-sub">Obtenez en quelques secondes une description persuasive, structurée pour Google et prête à publier sur votre boutique.</p>
<div class="pills-row">
    <span class="pill-item">✓ Optimisé SEO Google</span>
    <span class="pill-item">✓ Copywriting anti-clichés</span>
    <span class="pill-item">✓ Export propre sans code</span>
</div>
""", unsafe_allow_html=True)

# --- FORMULAIRE ---
with st.form("form_fiche", clear_on_submit=False):
    name = st.text_input(
        "Nom du produit",
        placeholder="Ex : Montre de sport étanche noire"
    )
    features = st.text_area(
        "Points forts & informations clés",
        placeholder="Ex : Étanche 50 m, bracelet silicone respirant, autonomie 14 jours, garantie 2 ans",
        height=110
    )
    col1, col2 = st.columns(2)
    with col1:
        plateforme = st.selectbox(
            "Plateforme de vente",
            ["Shopify / WooCommerce", "Amazon", "Etsy / Créateur", "Vinted / Leboncoin"]
        )
    with col2:
        ton = st.selectbox(
            "Style d'écriture",
            ["Vendeur & persuasif", "Sobre & haut de gamme", "Direct & technique"]
        )
    cible = st.text_input(
        "Client cible (optionnel)",
        placeholder="Ex : coureurs débutants, entrepreneurs, parents pressés…"
    )
    btn = st.form_submit_button("⚡ Générer ma fiche produit")

# --- GÉNÉRATION ---
if btn:
    if not GROQ_API_KEY:
        st.error("Clé API Groq introuvable dans les Secrets Streamlit.")
    elif not name.strip() or not features.strip():
        st.warning("Renseigne le nom du produit et au moins un point fort avant de lancer.")
    else:
        st.session_state["count"] += 1
        if st.session_state["count"] == 20:
            envoyer_mail(20)

        cible_txt = cible.strip() if cible.strip() else "acheteurs en ligne exigeants"

        system_prompt = (
            "Tu es un copywriter e-commerce senior et expert SEO francophone payé très cher pour augmenter les taux de conversion. "
            "Tu écris des fiches produits précises, crédibles, rythmées et orientées résultats concrets pour l'acheteur. "
            "Tu n'inventes JAMAIS de chiffres, matières, certifications ou garanties non fournis. "
            "Tu interdis totalement les clichés d'IA ('Découvrez', 'Révolutionnaire', 'N'attendez plus', 'Alliant style et confort', 'Indispensable'). "
            "Chaque phrase doit rassurer et donner envie de passer commande."
        )

        user_prompt = f"""Rédige une fiche produit SEO prête à publier en français.
Produit : {name.strip()}
Points forts / infos : {features.strip()}
Plateforme cible : {plateforme}
Client cible : {cible_txt}
Style : {ton}

Respecte STRICTEMENT cette structure :
## [Titre SEO orienté clic et bénéfice — max 70 caractères]

**[Accroche directe de 2 phrases qui cible un problème concret et montre la solution]**

### Ce que vous y gagnez
- **[Bénéfice clé 1]** : impact concret au quotidien
- **[Bénéfice clé 2]** : impact concret au quotidien
- **[Bénéfice clé 3]** : impact concret au quotidien
- **[Bénéfice clé 4]** : impact concret au quotidien
- **[Bénéfice clé 5]** : impact concret au quotidien

### Pourquoi choisir ce modèle ?
2 courts paragraphes fluides qui lèvent les hésitations avant achat (pas de pavé).

### Caractéristiques
Liste courte et propre reprenant uniquement les données fournies.

### Questions fréquentes (FAQ)
3 questions/réponses courtes et rassurantes sur l'usage, l'entretien ou la compatibilité.

### Passez à l'action
1 phrase finale sobre et incitative orientée achat.

---
**Méta-description SEO (max 155 caractères) :** [texte optimisé pour Google]"""

        with st.spinner("Rédaction de votre fiche haute conversion…"):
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

# --- AFFICHAGE PROPRE ---
if st.session_state["derniere_fiche"]:
    with st.container(border=True):
        st.markdown(st.session_state["derniere_fiche"])

    nom_fichier = "".join(
        c for c in st.session_state["dernier_nom"]
        if c.isalnum() or c in (" ", "-", "_")
    ).strip().replace(" ", "_") or "fiche_produit"

    fiche_propre_txt = nettoyer_pour_txt(st.session_state["derniere_fiche"])

    st.download_button(
        label="📥 Télécharger la fiche prête à publier (.txt propre)",
        data=fiche_propre_txt.encode("utf-8"),
        file_name=f"{nom_fichier}.txt",
        mime="text/plain"
    )

    with st.expander("📋 Copier le texte propre en 1 clic"):
        st.code(fiche_propre_txt, language=None)

st.markdown('<div class="footer-note">Outil optimisé pour la conversion e-commerce &amp; le référencement Google.</div>', unsafe_allow_html=True)
