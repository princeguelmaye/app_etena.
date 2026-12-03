import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, timedelta

# ==========================================
# 1. INITIALISATION DE LA BASE DE DONNÉES
# ==========================================
def init_db():
    conn = sqlite3.connect('holding_etena.db')
    c = conn.cursor()
    
    # Table du Cheptel (Moutons Balami)
    c.execute('''CREATE TABLE IF NOT EXISTS cheptel (
                    id_boucle TEXT PRIMARY KEY,
                    sexe TEXT,
                    date_naissance TEXT,
                    id_pere TEXT,
                    id_mere TEXT,
                    statut TEXT,
                    box TEXT,
                    poids_actuel REAL
                )''')
    
    # Table des Saillies & Reproduction
    c.execute('''CREATE TABLE IF NOT EXISTS reproduction (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_brebis TEXT,
                    id_belier TEXT,
                    date_saillie TEXT,
                    date_mise_bas_prevue TEXT
                )''')
    
    # Table Financière (Etena + Tricycles Boutalbagar)
    c.execute('''CREATE TABLE IF NOT EXISTS finance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date_op TEXT,
                    pole TEXT,
                    type_op TEXT,
                    categorie TEXT,
                    montant REAL,
                    description TEXT
                )''')
    
    # Table Abonnements Tricycle Boutalbagar
    c.execute('''CREATE TABLE IF NOT EXISTS tricycles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom_client TEXT,
                    quartier TEXT,
                    telephone TEXT,
                    tarif_mensuel REAL,
                    statut_paiement TEXT
                )''')
    conn.commit()
    conn.close()

# ==========================================
# 2. ALGORITHME ANTI-CONSANGUINITÉ
# ==========================================
def verifier_consanguinite(id_brebis, id_belier):
    conn = sqlite3.connect('holding_etena.db')
    c = conn.cursor()
    
    c.execute("SELECT id_pere, id_mere FROM cheptel WHERE id_boucle=?", (id_brebis,))
    brebis = c.fetchone()
    
    c.execute("SELECT id_pere, id_mere FROM cheptel WHERE id_boucle=?", (id_belier,))
    belier = c.fetchone()
    conn.close()
    
    if not brebis or not belier:
        return True, "Erreur : Animal introuvable dans la base."
    
    pere_brebis, mere_brebis = brebis
    pere_belier, mere_belier = belier
    
    # Règle 1 : Le bélier est le père de la brebis
    if pere_brebis == id_belier:
        return True, f"ALERTE ROUGE : {id_belier} est le PÈRE direct de {id_brebis} !"
    
    # Règle 2 : La brebis est la mère du bélier
    if mere_belier == id_brebis:
        return True, f"ALERTE ROUGE : {id_brebis} est la MÈRE directe de {id_belier} !"
    
    # Règle 3 : Frère et Sœur (même père ou même mère connus)
    if (pere_brebis and pere_brebis == pere_belier) or (mere_brebis and mere_brebis == mere_belier):
        return True, f"ALERTE ROUGE : {id_brebis} et {id_belier} sont FRÈRE et SŒUR (parent commun) !"
    
    return False, "ACCORD GÉNÉTIQUE VALIDÉ : Aucun lien de consanguinité détecté."

# ==========================================
# 3. INTERFACE UTILISATEUR (STREAMLIT)
# ==========================================
st.set_page_config(page_title="ERP Holding Familiale - Tchad", layout="wide")
init_db()

st.title("🇹🇩 ERP Holding Familiale — Ferme d'Etena & Logistique Boutalbagar")
st.markdown("*Système de pilotage centralisé | Direction : Vladimir (Tech) • N'Djaména (Finance/Bio/Médical) • Dakar (Juridique)*")

menu = st.sidebar.radio("Navigation des Pôles", [
    "📊 Tableau de Bord Global",
    "🐑 Gestion Cheptel & R&D Génétique",
    "🌾 Calculateur Nutrition (Maralfalfa/Mil)",
    "🚛 Logistique & Tricycles (Boutalbagar)",
    "💰 Comptabilité & Trésorerie (CFO)"
])

conn = sqlite3.connect('holding_etena.db')

# --- MODULE 1 : TABLEAU DE BORD ---
if menu == "📊 Tableau de Bord Global":
    st.header("Vue d'Ensemble de la Holding")
    
    df_cheptel = pd.read_sql_query("SELECT * FROM cheptel", conn)
    df_finance = pd.read_sql_query("SELECT * FROM finance", conn)
    df_tricycles = pd.read_sql_query("SELECT * FROM tricycles", conn)
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Effectif Cheptel Etena", f"{len(df_cheptel)} têtes", "Objectif An 1 : 25")
    
    recettes = df_finance[df_finance['type_op'] == 'Recette / Apport']['montant'].sum()
    depenses = df_finance[df_finance['type_op'] == 'Dépense']['montant'].sum()
    solde = recettes - depenses
    
    col2.metric("Trésorerie Nette", f"{solde:,.0f} FCFA")
    col3.metric("Foyers Abonnés Boutalbagar", f"{len(df_tricycles)} foyers", "Cible : 250/tricycle")
    col4.metric("Revenu Mensuel Tricycle", f"{df_tricycles['tarif_mensuel'].sum():,.0f} FCFA")

# --- MODULE 2 : CHEPTEL & ANTI-CONSANGUINITÉ ---
elif menu == "🐑 Gestion Cheptel & R&D Génétique":
    st.header("Gestion du Cheptel Balami & Contrôle Génétique")
    
    tab1, tab2 = st.tabs(["➕ Enregistrer un Animal", "🧬 Vérificateur Anti-Consanguinité"])
    
    with tab1:
        with st.form("ajout_animal"):
            c1, c2, c3 = st.columns(3)
            id_b = c1.text_input("N° Boucle Auriculaire (ex: ET-F01)")
            sexe = c2.selectbox("Sexe", ["Femelle", "Mâle"])
            statut = c3.selectbox("Stade Physiologique", ["Brebis Vide", "Brebis Gestante", "Brebis Allaitante", "Bélier Reproducteur", "Agneau / Engraissement"])
            
            c4, c5, c6 = st.columns(3)
            id_p = c4.text_input("ID Père (laisser vide si acheté)", value="")
            id_m = c5.text_input("ID Mère (laisser vide si acheté)", value="")
            poids = c6.number_input("Poids actuel (kg)", min_value=1.0, max_value=150.0, value=35.0)
            box = st.selectbox("Emplacement Bergerie", ["Box 1 (Troupeau)", "Box 2 (Maternité)", "Box 3 (Quarantaine)", "Atelier Embouche"])
            
            if st.form_submit_button("Enregistrer dans la base"):
                try:
                    c = conn.cursor()
                    c.execute("INSERT INTO cheptel VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                              (id_b, sexe, datetime.now().strftime("%Y-%m-%d"), id_p, id_m, statut, box, poids))
                    conn.commit()
                    st.success(f"Animal {id_b} enregistré avec succès !")
                except sqlite3.IntegrityError:
                    st.error("Ce numéro de boucle existe déjà !")
        
        st.subheader("Inventaire Actuel à Etena")
        st.dataframe(pd.read_sql_query("SELECT * FROM cheptel", conn), use_container_width=True)

    with tab2:
        st.subheader("Contrôle Généalogique Avant Saillie (Pôle Biologie)")
        df_f = pd.read_sql_query("SELECT id_boucle FROM cheptel WHERE sexe='Femelle'", conn)
        df_m = pd.read_sql_query("SELECT id_boucle FROM cheptel WHERE sexe='Mâle'", conn)
        
        if not df_f.empty and not df_m.empty:
            choix_f = st.selectbox("Sélectionner la Brebis", df_f['id_boucle'])
            choix_m = st.selectbox("Sélectionner le Bélier", df_m['id_boucle'])
            
            if st.button("Vérifier la compatibilité génétique"):
                alerte, message = verifier_consanguinite(choix_f, choix_m)
                if alerte:
                    st.error(message)
                else:
                    st.success(message)
        else:
            st.info("Enregistrez au moins une brebis et un bélier pour tester la compatibilité.")

# --- MODULE 3 : CALCULATEUR NUTRITION ---
elif menu == "🌾 Calculateur Nutrition (Maralfalfa/Mil)":
    st.header("Calculateur Quotidien des Rations (Formule Mil Rouge)")
    st.info("Formule Concentré : 55% Mil Rouge concassé + 43% Tourteau de coton + 2% Minéraux/Sel")
    
    df_c = pd.read_sql_query("SELECT statut, COUNT(*) as nb FROM cheptel GROUP BY statut", conn)
    
    # Grille de rationnement (en kg)
    rations = {
        "Brebis Vide": {"maralfalfa": 3.5, "concentre": 0.10},
        "Brebis Gestante": {"maralfalfa": 4.0, "concentre": 0.35},
        "Brebis Allaitante": {"maralfalfa": 4.5, "concentre": 0.60},
        "Bélier Reproducteur": {"maralfalfa": 4.0, "concentre": 0.50},
        "Agneau / Engraissement": {"maralfalfa": 3.0, "concentre": 0.65}
    }
    
    total_maralfalfa = 0
    total_concentre = 0
    
    for _, row in df_c.iterrows():
        st = row['statut']
        nb = row['nb']
        if st in rations:
            total_maralfalfa += nb * rations[st]['maralfalfa']
            total_concentre += nb * rations[st]['concentre']
            
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Maralfalfa Haché / jour", f"{total_maralfalfa:.1f} kg")
    c2.metric("Mil Rouge Concassé / jour", f"{total_concentre * 0.55:.2f} kg")
    c3.metric("Tourteau de Coton / jour", f"{total_concentre * 0.43:.2f} kg")
    c4.metric("Minéraux & Sel / jour", f"{total_concentre * 0.02:.2f} kg")

# --- MODULE 4 : TRICYCLES BOUTALBAGAR ---
elif menu == "🚛 Logistique & Tricycles (Boutalbagar)":
    st.header("Gestion de la Pré-Collecte d'Ordures — Boutalbagar")
    
    with st.form("ajout_foyer"):
        c1, c2, c3 = st.columns(3)
        nom = c1.text_input("Nom du Chef de Foyer / Concession")
        quartier = c2.text_input("Carré / Zone (Boutalbagar)", value="Boutalbagar Nord")
        tel = c3.text_input("Téléphone (Tigo/Airtel)")
        tarif = st.number_input("Abonnement Mensuel (FCFA)", value=1500, step=500)
        
        if st.form_submit_button("Ajouter le foyer abonné"):
            c = conn.cursor()
            c.execute("INSERT INTO tricycles (nom_client, quartier, telephone, tarif_mensuel, statut_paiement) VALUES (?, ?, ?, ?, ?)",
                      (nom, quartier, tel, tarif, "Payé"))
            conn.commit()

