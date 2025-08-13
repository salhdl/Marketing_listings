  # Mets ta clé ici ou via GOOGLE_API_KEY
import os
import streamlit as st

from agno.agent import Agent
from agno.models.google import Gemini

# ------------------------------------------------------------
MODEL = Gemini(id="gemini-2.0-flash", api_key="AIzaSyAlMVCqCy9dURLZpHa4xTvAdGUPyYi_5qQ")   # Mets ta clé ici ou via GOOGLE_API_KEY

# ------------------------------------------------------------
# Fonction utilitaire pour récupérer uniquement le texte de sortie
def get_output_text(result):
    if hasattr(result, "content") and result.content:
        return result.content
    if hasattr(result, "output_text") and result.output_text:
        return result.output_text
    if hasattr(result, "output"):
        try:
            return result.output()
        except:
            pass
    if hasattr(result, "outputs") and result.outputs:
        content = result.outputs[0].content
        if isinstance(content, list):
            return "\n".join(
                [c["text"] if isinstance(c, dict) and "text" in c else str(c) for c in content]
            )
        return str(content)
    return str(result)

# ------------------- Agents --------------------------------
listing_agent = Agent(
    model=MODEL,
    instructions=(
        "Tu es ListingCreatorAgent. "
        "Entrées: Assets (URLs de photos/plan), Features (JSON simple), "
        "Neighborhood notes, Disclosures list. "
        "Sorties: SEO copy (court/long), puces, alt text, "
        "package MLS prêt (décrire le contenu), flags fair-housing. "
        "Donne des sections courtes et claires."
    ),
)

campaign_agent = Agent(
    model=MODEL,
    instructions=(
        "Tu es MarketingCampaignBot. "
        "Entrées: Geo ring, budget & objectif CPA, creative set, durée. "
        "Sorties: Channel split, daily pacing + bid changes, "
        "lift forecast bref, change log avec rollback. "
        "Plan simple et actionnable."
    ),
)

showing_agent = Agent(
    model=MODEL,
    instructions=(
        "Tu es ShowingCoordinatorAgent. "
        "Entrées: Slots (ISO-8601), Access ({lockbox:'1234', notes:'pets'}), "
        "Calendars (ICS/OAuth). "
        "Sorties: visites confirmées + invitations ICS, rappels + liens de "
        "replanification, formulaire de feedback + résumé. "
        "Reste concis et pratique."
    ),
)

# ------------------- UI ------------------------------------
st.set_page_config(page_title="Marketing & Listings (Gemini)", page_icon="🏠", layout="centered")
st.title("🏠 Marketing & Listings – 3 agents (Agno + Streamlit + Gemini)")

with st.sidebar:
    st.markdown("### Paramètres")
    model_id = st.text_input("ID du modèle Gemini", value="gemini-2.0-flash")
    if model_id:
        listing_agent.model.id = model_id
        campaign_agent.model.id = model_id
        showing_agent.model.id = model_id
    st.caption("Met GOOGLE_API_KEY dans tes variables d'environnement.")

tab1, tab2, tab3 = st.tabs(["ListingCreatorAgent", "MarketingCampaignBot", "ShowingCoordinatorAgent"])

# --- Tab 1 --------------------------------------------------
with tab1:
    st.subheader("ListingCreatorAgent")
    with st.form("form_listing"):
        assets = st.text_area("Assets (URLs photos/plan, une par ligne)")
        features = st.text_area('Features (ex: {"pool": true, "view": "bay", "parking": 2})')
        neighborhood = st.text_area("Neighborhood notes")
        disclosures = st.text_area("Disclosures list (liste à puces)")
        submitted = st.form_submit_button("Générer la sortie")
    if submitted:
        prompt = (
            "Crée le livrable d'annonce à partir des données suivantes.\n\n"
            f"Assets:\n{assets}\n\n"
            f"Features:\n{features}\n\n"
            f"Neighborhood notes:\n{neighborhood}\n\n"
            f"Disclosures list:\n{disclosures}\n\n"
            "Livrables: SEO copy (court/long), puces, alt text, "
            "package MLS (décrire fichiers), flags fair-housing."
        )
        result = listing_agent.run(prompt)
        st.markdown(get_output_text(result))

# --- Tab 2 --------------------------------------------------
with tab2:
    st.subheader("MarketingCampaignBot")
    with st.form("form_campaign"):
        geo = st.text_input("Geo ring (ex: 10km autour de …)")
        budget = st.text_input("Budget & objectif CPA (ex: 5000€ / CPA 50€)")
        creatives = st.text_area("Creative set (formats, assets, messages)")
        duration = st.text_input("Durée (ex: 30 jours)")
        submitted2 = st.form_submit_button("Proposer un plan")
    if submitted2:
        prompt = (
            "Propose un plan média simple et actionnable.\n\n"
            f"Geo ring: {geo}\n"
            f"Budget & objectif CPA: {budget}\n"
            f"Creative set: {creatives}\n"
            f"Durée: {duration}\n\n"
            "Livrables: Channel split, daily pacing + bid changes, "
            "lift forecast bref, change log avec rollback."
        )
        result = campaign_agent.run(prompt)
        st.markdown(get_output_text(result))

# --- Tab 3 --------------------------------------------------
with tab3:
    st.subheader("ShowingCoordinatorAgent")
    with st.form("form_showing"):
        slots = st.text_area("Slots (ISO-8601, une plage par ligne)")
        access_info = st.text_area('Access (ex: {"lockbox":"1234", "notes":"pets"})')
        calendars = st.text_area("Calendars (lien ICS ou info OAuth)")
        submitted3 = st.form_submit_button("Planifier les visites")
    if submitted3:
        prompt = (
            "Coordonne les visites à partir des données suivantes.\n\n"
            f"Slots (ISO):\n{slots}\n\n"
            f"Access:\n{access_info}\n\n"
            f"Calendars:\n{calendars}\n\n"
            "Livrables: visites confirmées + invitations ICS, rappels + liens de "
            "replanification, formulaire de feedback + résumé."
        )
        result = showing_agent.run(prompt)
        st.markdown(get_output_text(result))
