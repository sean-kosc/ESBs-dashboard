import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="ESB Dashboard", layout="wide")

# --- BARRE DE NAVIGATION ---
page = st.sidebar.selectbox("Select a dashboard", [
    "Fuel Types Overview",
    "Electric School Bus (ESB) Adoption",
    "School District Explorer"
])

# --- PAGE 1 : Fuel Types Overview ---
if page == "Fuel Types Overview":
    # === Titre & introduction ===
    st.title("All U.S. school buses: Diesel and gasoline dominate school bus fuel types")
    st.markdown("""
    This dashboard allows you to explore the **fuel types used by school buses** in each U.S. state.  
    Compare the prevalence of diesel, gasoline, electric, and alternative fuels to better understand the ongoing transition toward cleaner transportation and how states differ in their adoption of electric school buses.
    """)

    # === Lecture du dataset ===
    @st.cache_data
    def load_state_summary():
        file = "Dataset of U.S. School Bus Fleets_FULL_v3_2024-05-10.xlsx"
        return pd.read_excel(file, sheet_name="State summary", header=1)

    df = load_state_summary()


    # Renommage des colonnes pour faciliter la manipulation
    df = df.rename(columns={
        "State": "State",
        "Diesel": "Diesel",
        "Gasoline": "Gasoline",
        "Propane": "Propane",
        "Electric": "Electric",
        "Natural gas": "Natural gas",
        "Hybrid (all types)": "Hybrid",
        "Alternative fuel (not otherwise specified)": "Alternative",
        "CNG": "CNG",
        "Flexible Fuel": "Flexible Fuel",
        "Fuel type unknown": "Unknown",
        "Total number of buses": "Total"
    })

    # Suppression des lignes vides
    df = df[df["State"].notna() & (df["State"] != "State")]
    # Liste des colonnes de carburant à analyser
    fuel_cols = ["Diesel", "Gasoline", "Propane", "Electric", "Natural gas", "Hybrid", "Alternative", "CNG", "Flexible Fuel", "Unknown"]
    # Conversion des colonnes en entiers
    for col in fuel_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    df["Total"] = pd.to_numeric(df["Total"], errors="coerce")

    # === Sélecteurs ===
    # Sélecteur d’état
    selected_state = st.selectbox("Select a state", sorted(df["State"].unique()), index=sorted(df["State"].unique()).index("Georgia"))
    # Sélecteur du mode d’affichage
    view_type = st.radio("Display mode", ["Grouped bar", "Stacked bar"], horizontal=True)

    # === Données du state sélectionné ===
    data = df[df["State"] == selected_state].iloc[0]
    df_fuel = pd.DataFrame({
        "Fuel type": fuel_cols,
        "Number of buses": [data[col] for col in fuel_cols]
    })

    # === Couleurs ===
    color_map = {
        "Diesel": "#f4b400",
        "Gasoline": "#007c91",
        "Propane": "#26447B",
        "Electric": "#3F8E4F",
        "Natural gas": "#7B1E1E",
        "Hybrid": "#E4A9C3",
        "Alternative": "#f28e2b",
        "CNG": "#882EA0",
        "Flexible Fuel": "#cfc0e1",
        "Unknown": "#a0a0a0"
    }

    # === Option : masquer ou afficher les valeurs "Unknown" ===
    display_unknown = st.checkbox("Show 'Unknown' fuel type", value=True)
    if not display_unknown:
        df_fuel = df_fuel[df_fuel["Fuel type"] != "Unknown"]

    # === Graphique principal ===
    if view_type == "Grouped bar":
        fig = px.bar(
            df_fuel,
            x="Fuel type",
            y="Number of buses",
            color="Fuel type",
            color_discrete_map=color_map,
            title=f"School bus fuel types in {selected_state}",
            height=500
        )
        fig.update_layout(showlegend=False)
    else:
        # Barres empilées
        fig = px.bar(
            df_fuel,
            x=[selected_state] * len(df_fuel),
            y="Number of buses",
            color="Fuel type",
            color_discrete_map=color_map,
            title=f"School bus fuel types in {selected_state}",
            height=500
        )
        fig.update_layout(barmode="stack")

    st.plotly_chart(fig) # Affichage du graphique

    # === Total des bus pour l’état sélectionné ===
    total_buses = int(data["Total"]) if not pd.isna(data["Total"]) else 0

    # === Calcul des pourcentages des principaux carburants ===
    diesel_pct = round((data["Diesel"] / total_buses) * 100, 1) if total_buses else 0
    gasoline_pct = round((data["Gasoline"] / total_buses) * 100, 1) if total_buses else 0
    propane_pct = round((data["Propane"] / total_buses) * 100, 1) if total_buses else 0
    electric_pct = round((data["Electric"] / total_buses) * 100, 1) if total_buses else 0
    hybrid_pct = round((data["Hybrid"] / total_buses) * 100, 1) if total_buses else 0

    st.markdown(f"**Total number of buses in {selected_state}: {total_buses:,}**")
    st.markdown(
        f"""
        In **{selected_state}**, diesel buses remain dominant, accounting for approximately **{diesel_pct}%** of the total fleet.  
        Electric buses represent only **{electric_pct}%**.  
        """
    )

    # === Key Insights box ===
    st.markdown(
        f"""
        <div style="
            background-color: #222;
            border-radius: 10px;
            padding: 16px;
            margin-top: 20px;
            box-shadow: 0px 2px 10px rgba(0,0,0,0.15);
        ">
        <h4 style="color:#f4b400;">Key Insights for {selected_state}</h4>
        <ul>
            <li><b>Diesel:</b> {data['Diesel']:,} buses ({diesel_pct}%)</li>
            <li><b>Gasoline:</b> {data['Gasoline']:,} buses ({gasoline_pct}%)</li>
            <li><b>Propane:</b> {data['Propane']:,} buses ({propane_pct}%)</li>
            <li><b>Electric:</b> {data['Electric']:,} buses ({electric_pct}%)</li>
            <li><b>Hybrid:</b> {data['Hybrid']:,} buses ({hybrid_pct}%)</li>
            <li><b>Total number of buses:</b> {total_buses:,} buses</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    # === Sources ===
    st.markdown("---")
    st.markdown("""
    **Source:** [Electric School Bus Data Dashboard](https://electricschoolbusinitiative.org/electric-school-bus-data-dashboard)  
    """)


# --- PAGE 2 : ESB Adoption Overview ---
elif page == "Electric School Bus (ESB) Adoption":
    st.title("Electric school buses are committed in nearly all states")

    # Introduction
    st.markdown("""
    This dashboard presents an overview of **electric school bus (ESB) adoption** across U.S. states.
    It helps visualize how far each region has progressed in the transition to cleaner transportation
    """)

    # Lecture des données
    @st.cache_data
    def load_esb_adoption_data():
        file = "ESB_adoption_dataset_v9_update_june_2025.xlsx"
        df_district = pd.read_excel(file, sheet_name="1. District-level data", header=0)
        df_state = pd.read_excel(file, sheet_name="3. State-level data", header=0)
        return df_district, df_state

    df_district, df_state = load_esb_adoption_data()

    # Colonnes à sommer
    state_col_district = next((col for col in df_district.columns if "State" in str(col)), None)
    committed_col = next((col for col in df_district.columns if "3a. Number of ESBs committed" in str(col)), None)
    awarded_col = next((col for col in df_district.columns if "3c. Number of ESBs awarded" in str(col)), None)
    ordered_col = next((col for col in df_district.columns if "3d. Number of ESBs ordered" in str(col)), None)
    delivered_col = next((col for col in df_district.columns if "3b. Number of delivered or operating ESBs" in str(col)), None)

    state_col_state = next((col for col in df_state.columns if "State" in str(col)), None)
    students_col = next((col for col in df_state.columns if "8a. Approximate total number of students riding ESBs" in str(col)), None)

    # Si toutes les colonnes clés sont bien trouvées
    if all([state_col_district, committed_col, awarded_col, ordered_col, delivered_col, state_col_state, students_col]):
        # Création de la liste des États disponibles 
        states_raw = df_state[state_col_state].dropna().unique()
        states = [s.strip().capitalize() for s in states_raw if str(s).strip().upper() != "#TOTAL"]
        states = sorted(states)
        # Valeur par défaut
        default_state = "Georgia" if "Georgia" in states else states[0]
        selected_state = st.selectbox("Select a state", states, index=states.index(default_state))

        # Filtre district-level data
        mask = df_district[state_col_district].apply(lambda x: str(x).strip().capitalize()) == selected_state
        sum_committed = pd.to_numeric(df_district.loc[mask, committed_col], errors="coerce").sum()
        sum_awarded = pd.to_numeric(df_district.loc[mask, awarded_col], errors="coerce").sum()
        sum_ordered = pd.to_numeric(df_district.loc[mask, ordered_col], errors="coerce").sum()
        sum_delivered = pd.to_numeric(df_district.loc[mask, delivered_col], errors="coerce").sum()

        # Filtre state-level data
        mask_state = df_state[state_col_state].apply(lambda x: str(x).strip().capitalize()) == selected_state
        sum_students = pd.to_numeric(df_state.loc[mask_state, students_col], errors="coerce").sum()

        # Couleurs
        kpi_colors = [
            "#8B2323",  # committed
            "#21889B",  # awarded
            "#388E3C",  # ordered
            "#3F51B5",  # delivered
            "#A12B5A"   # students
        ]
        kpi_labels = [
            "Total committed ESBs",
            "Awarded ESBs",
            "Ordered ESBs",
            "Delivered or operating ESBs",
            "Students riding ESBs"
        ]
        kpi_values = [
            f"{int(sum_committed):,}",
            f"{int(sum_awarded):,}",
            f"{int(sum_ordered):,}",
            f"{int(sum_delivered):,}",
            f"{int(sum_students):,}"
        ]

        st.markdown("""
        <style>
        .kpi-row {display: flex; gap: 24px; margin-bottom: 24px; justify-content: center; flex-wrap: nowrap;}
        .kpi-box {
            background: var(--kpi-bg, #eee);
            color: white;
            border-radius: 32px;
            box-shadow: 0 2px 12px rgba(0,0,0,0.12);
            padding: 18px 32px 12px 32px;
            min-width: 160px;
            text-align: center;
            font-family: inherit;
            font-size: 2.2rem;
            font-weight: 700;
            margin: 0;
            position: relative;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }
        .kpi-label {
            font-size: 1.1rem;
            font-weight: 400;
            margin-top: 2px;
            color: #fff;
            text-shadow: 0 1px 2px rgba(0,0,0,0.10);
        }
        </style>
        <div class="kpi-row">
        """, unsafe_allow_html=True)

        # Affiche chaque KPI dans une box colorée
        for val, label, color in zip(kpi_values, kpi_labels, kpi_colors):
            st.markdown(f"""
            <div class='kpi-box' style='background:{color};'>
                {val}<div class='kpi-label'>{label}</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # Explication
        st.markdown("""
        **How to read these numbers**:
        - **Committed ESBs**: Total number of electric buses officially planned for deployment in the selected state.
        - **Awarded ESBs**: Buses that have received funding or grants but are not yet ordered.
        - **Ordered ESBs**: Buses officially ordered by school districts or authorities.
        - **Delivered or operating ESBs**: Buses already delivered or currently in service.
        - **Students riding ESBs**: Estimated number of students currently benefiting from electric transportation.
        """)

        st.markdown("""
        ---
        **Why it matters:**  
        Transitioning to electric school buses is key to reducing students’ exposure to air pollution,  
        cutting greenhouse gas emissions, and promoting equity in public education systems.  
        """)

        # Source
        st.markdown("---")
        st.markdown("""
        **Source:** [Electric School Bus Data Dashboard](https://electricschoolbusinitiative.org/electric-school-bus-data-dashboard)  
        """)


# --- PAGE 3 : School District Explorer ---
elif page == "School District Explorer":
    st.title("School District Explorer")

    # Texte introductif
    st.markdown("""
    This interactive view lets you analyze school bus fleets by district.
    You’ll see how many buses run on diesel, electric, or other fuels and how old those buses are.
    Use the selectors below to explore your state or district of interest.
    """)

    # Lecture des données
    @st.cache_data
    def load_district_summary():
        file = "Dataset of U.S. School Bus Fleets_FULL_v3_2024-05-10.xlsx"
        return pd.read_excel(file, sheet_name="District summary", header=1)

    df = load_district_summary()


    # Colonnes principales 
    state_col = "State"
    district_col = "School district or primary user"
    total_buses_col = "Total number of buses"

    # Nettoyage du dataset (supprime les lignes avec des valeurs manquantes, formate les champs État et District)
    df = df[df[state_col].notna() & df[district_col].notna()]
    df[state_col] = df[state_col].astype(str).str.strip().str.capitalize()
    df[district_col] = df[district_col].astype(str).str.strip()

    # Sélection État et District
    states = sorted(df[state_col].unique())
    default_state = "Georgia" if "Georgia" in states else states[0]
    selected_state = st.selectbox("Select a State", states, index=states.index(default_state))

    # Filtrage des districts pour l’état sélectionné
    filtered_state = df[df[state_col] == selected_state]
    districts = sorted(filtered_state[district_col].unique())
    default_district = "Clayton County" if "Clayton County" in districts else districts[0]
    selected_district = st.selectbox("Select a School District", districts, index=districts.index(default_district))

    # Récupère les données uniquement pour le district sélectionné
    row = filtered_state[filtered_state[district_col] == selected_district]

    if not row.empty:
        st.markdown(f"### {selected_district}, {selected_state}")

        st.markdown(f"""
        This section displays two key indicators about the school bus fleet in **{selected_district}**:
        - The distribution of **fuel types** currently used
        - The **age groups** of buses, showing how modern or outdated the fleet is  
        """)
        
        # ============================================================
        # GRAPHE 1 : Fuel Types (Diesel, Gasoline, Electric, etc.)
        # ============================================================

        #Crée un dataframe des carburants utilisés dans le district sélectionné
        fuel_cols = ["Diesel", "Gasoline", "Propane", "Electric", "Natural gas", "Hybrid (all types)"]
        df_fuel = pd.DataFrame({
            "Fuel Type": fuel_cols,
            "Number of Buses": [
                int(row[col].values[0]) if col in row.columns and not pd.isna(row[col].values[0]) else 0
                for col in fuel_cols
            ]
        })

        # Création d’un graphique à barres pour représenter le nombre de bus par type de carburant
        fig_fuel = px.bar(
            df_fuel,
            x="Fuel Type",
            y="Number of Buses",
            text="Number of Buses",
            color="Fuel Type",
            color_discrete_map={
                "Diesel": "#f4b400",
                "Gasoline": "#007c91",
                "Propane": "#26447B",
                "Electric": "#3F8E4F",
                "Natural gas": "#7B1E1E",
                "Hybrid (all types)": "#E4A9C3"
            },
            title=f"School bus fuel types in {selected_district}"
        )
        fig_fuel.update_traces(textposition="outside")
        fig_fuel.update_layout(showlegend=False, height=450)

        # ============================================================
        # GRAPHE 2 : Bus Age Groups
        # ============================================================

        #Construction du dataframe pour représenter l’âge des bus
        age_count_cols = [
            "Number of buses 2020-newer",
            "Number of buses 2010-2019",
            "Number of buses 2000-2009",
            "Number of buses 1999 and older",
            "Number of buses with age unknown"
        ]
        age_labels = [
            "2020 or newer",
            "2010-2019",
            "2000-2009",
            "1999 or older",
            "Age unknown"
        ]

        df_age = pd.DataFrame({
            "Bus Age Group": age_labels,
            "Number of Buses": [
                int(row[col].values[0]) if col in row.columns and not pd.isna(row[col].values[0]) else 0
                for col in age_count_cols
            ]
        })

        fig_age = px.bar(
            df_age,
            x="Bus Age Group",
            y="Number of Buses",
            text="Number of Buses",
            color="Bus Age Group",
            color_discrete_sequence=px.colors.qualitative.Vivid,
            title=f"School bus age groups in {selected_district}"
        )
        fig_age.update_traces(textposition="outside")
        fig_age.update_layout(showlegend=False, height=450)

        # ============================================================
        # AFFICHAGE : les deux graphes côte à côte
        col1, col2 = st.columns(2)
        col1.plotly_chart(fig_fuel, use_container_width=True)
        col2.plotly_chart(fig_age, use_container_width=True)

        # ============================================================
        # KPI : Total buses
        total_display = int(row[total_buses_col].values[0]) if total_buses_col in row else "N/A"
        st.markdown(f"**Total number of buses:** {total_display:,}")

        st.markdown("""
        A high number of diesel buses may indicate a slower transition to cleaner energy.  
        Electric and hybrid buses are still rare in most districts.  
        """)

        # Source
        st.markdown("---")
        st.markdown("""
        **Source:** [Electric School Bus Data Dashboard](https://electricschoolbusinitiative.org/electric-school-bus-data-dashboard)  
        """)

    else:
        st.warning("No data found for the selected district.")
