import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Történelmi Jólét és Társadalmi Rétegződés",
    page_icon="🏛️",
    layout="wide"
)

# --- ADATBÁZIS ---
ERAS_DATA = {
    "Palesztina (Kr. u. 30 körül – Jézus kora)": {
        "description": "Júdea és Galilea társadalmi-gazdasági rétegződése a római uralom és a templomi adórendszer idején (Friesen–Longenecker modell alapján).",
        "currency": "dénár",
        "ppp_rate": 13500,
        "subsistence_annual": 275,
        "total_population": 700000,
        "map_center": {"lat": 32.15, "lon": 35.25},
        "map_zoom": 7.5,
        "locations": [
            {
                "name": "Jeruzsálem (Júdea)",
                "lat": 31.7767,
                "lon": 35.2345,
                "tier": "Top 1% központ & Koldusok",
                "size": 35,
                "desc": "A főpapi arisztokrácia (Annás, Kajafás) palotái és a Templom gazdasági központja. Ugyanakkor a zarándokok alamizsnája miatt itt gyűlt össze a legtöbb koldus és beteg (pl. Betesda-tó)."
            },
            {
                "name": "Tiberias (Galilea)",
                "lat": 32.7922,
                "lon": 35.5312,
                "tier": "Top 1% (Udvari elit)",
                "size": 25,
                "desc": "Heródes Antipász székhelye. Római mintára épült luxusváros, az adóbevételek és a földbirtokos elit központja."
            },
            {
                "name": "Kapernaum (Galilea)",
                "lat": 32.8803,
                "lon": 35.5753,
                "tier": "Top 2–10% & Halászok (6–9. decilis)",
                "size": 20,
                "desc": "Fontos kereskedelmi és vámszedő állomás (Máté). Itt éltek a vállalkozó halászok (Zebedeus család) és a kisbirtokos halászok (Péter, András)."
            },
            {
                "name": "Názáret (Galilea)",
                "lat": 32.7019,
                "lon": 35.3035,
                "tier": "6–9. decilis (Kisparasztok, kézművesek)",
                "size": 15,
                "desc": "Pár száz fős falusias település. Önellátó földművesek és kézművesek (ácsok – József és Jézus) otthona, közvetlen közel a gazdag Szepphórisz építkezéseihez."
            },
            {
                "name": "Jerikó (Júdea)",
                "lat": 31.8595,
                "lon": 35.4444,
                "tier": "Top 2–10% & Út menti koldusok",
                "size": 18,
                "desc": "Gazdag oázisváros és kereskedelmi csomópont, a fővámszedők (Zakeus) központja, valamint a jeruzsálemi zarándokút koldusainak (Bartimeus) gyűjtőhelye."
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Uralkodói és főpapi elit)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 35.0,
                "household_size": "15–50+ fő",
                "head_count": "1 fő",
                "family_count": "5–8 fő",
                "servants_count": "10–40+ fő",
                "intra_household_dist": "A családfő (pater familias) rendelkezik a teljes vagyonnal; a szűk család luxusban él; a 10–40+ szolga, rabszolga és testőr ellátása fejenként évi 50–80 dénár értékű kosztot és kvártélyt jelent, így a hatalmas fennmaradó összeg teljes egészében az elit családé.",
                "denarii_min": 50000,
                "denarii_max": 500000,
                "denarii_avg": 150000,
                "roles": "Heródes Antipász és udvara, római helytartó környezete, főpapi családok (Annás, Kajafás), jeruzsálemi nagybirtokosok.",
                "wealth_notes": "Hatalmas földbirtokok, paloták, templomi kincstár feletti kontroll. A megtermelt javak közel harmadát-felét ez a réteg fölözte le.",
                "living_standard": "Milliárdos nagyvállalkozói / oligarcha szint; teljes adómentesség és korlátlan luxus."
            },
            {
                "tier": "Top 2–10% (Kereskedők, fővámszedők, jómódú gazdák)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 28.0,
                "household_size": "7–12 fő",
                "head_count": "1 fő",
                "family_count": "4–7 fő",
                "servants_count": "2–4 fő",
                "intra_household_dist": "A családfő irányítja a vállalkozást és a közös kasszát; a családtagok kényelmesen élnek; a 2–4 házi rabszolga vagy állandó cseléd kosztot, szállást és egyszerű ruházatot kap.",
                "denarii_min": 1000,
                "denarii_max": 25000,
                "denarii_avg": 6000,
                "roles": "Városi előkelők, fővámszedők (pl. Zakeus), hajótulajdonos halászvállalkozók (Zebedeus család), jómódú földbirtokosok.",
                "wealth_notes": "Saját kőház, termőföld, szolgák/rabszolgák, jelentős gabona- és pénztartalék.",
                "living_standard": "Felső-középosztálytól a milliomos szintig; éhínség idején sem kerültek veszélybe."
            },
            {
                "tier": "6–9. decilis (Önellátó kisparasztok, ácsok, halászok)",
                "short": "6–9. decilis",
                "share_pct": 40.0,
                "income_share_pct": 23.0,
                "household_size": "5–7 fő",
                "head_count": "1 fő",
                "family_count": "4–6 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nincsenek állandó házi szolgák (legfeljebb aratáskor 1 idény-napszámos); minden családtag együtt dolgozik a műhelyben vagy a földön, a bevétel közös megélhetésre megy.",
                "denarii_min": 300,
                "denarii_max": 650,
                "denarii_avg": 450,
                "roles": "Kisbirtokos parasztok, önálló kézművesek (ácsok – mint József és Jézus), kisebb halászcsaládok (Péter, András).",
                "wealth_notes": "Kisebb családi ház, szerszámok, 1-2 igásállat vagy kis halászbárka, minimális tartalék.",
                "living_standard": "Éppen a fizikai létminimum felett; mai értelemben alsó-középosztály és mélyszegénység határa."
            },
            {
                "tier": "3–5. decilis (Földbérlők, rendszeres napszámosok)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 10.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nincsenek szolgák; a gyerekek már 6–8 éves kortól besegítenek a munkába, és minden fillér az alapvető élelemre és a földbérleti díjra megy el.",
                "denarii_min": 180,
                "denarii_max": 290,
                "denarii_avg": 235,
                "roles": "Földjüket elvesztett haszonbérlők (termés 50-66%-át leadták), városi napszámosok, alsóbb rangú léviták.",
                "wealth_notes": "Nincs saját földjük; egyszerű vályog- vagy kőkunyhó bérlése, magas eladósodási kockázat.",
                "living_standard": "Súlyos létbizonytalanság; 5-6 főre jutott ennyi jövedelem, állandó alultápláltság."
            },
            {
                "tier": "2. decilis (Alkalmi napszámosok, szegény özvegyek)",
                "short": "2. decilis",
                "share_pct": 10.0,
                "income_share_pct": 3.0,
                "household_size": "2–4 fő",
                "head_count": "1 fő (gyakran özvegy)",
                "family_count": "1–3 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Csonka vagy nagyon szűk családok; nincs eltartó vagy teljesen bizonytalan a napi kereset, nincs belső tartalék.",
                "denarii_min": 110,
                "denarii_max": 170,
                "denarii_avg": 140,
                "roles": "Idénymunkások, piactéren várakozó napszámosok (Máté 20), gyermekes szegény özvegyek.",
                "wealth_notes": "Gyakorlatilag nincs vagyonuk; alapvető használati tárgyak, gyakori adósrabszolgaság.",
                "living_standard": "Krónikus éhezés határa; ha nem volt aznap munka, nem volt vacsora."
            },
            {
                "tier": "1. decilis – Alsó 10% (Betegek, vakok, árvák, koldusok)",
                "short": "1. decilis",
                "share_pct": 10.0,
                "income_share_pct": 1.0,
                "household_size": "1–3 fő",
                "head_count": "1 fő (vagy árva)",
                "family_count": "0–2 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Gyakran teljesen egyedülálló koldusok vagy magukra maradt betegek, akiket a közösség alamizsnája tart el; nincs megosztható családi vagyon.",
                "denarii_min": 40,
                "denarii_max": 100,
                "denarii_avg": 70,
                "roles": "Munkaképtelen betegek, vakok, sánták (pl. Betesda-tó), leprások, elhagyott árvák, magatehetetlen öregek.",
                "wealth_notes": "Nulla vagyon (gyakran csak egyetlen felsőruha, amelyet zálogba sem lehetett venni – 2Móz 22,26).",
                "living_standard": "Puszta túlélés (zsinagógai alamizsna – cedáká); a közösség eltartotta őket, de munkaképes ember nem kaphatott segélyt."
            }
        ]
    }
}

# --- OLDALSÁV ---
st.sidebar.header("⚙️ Korszak és Beállítások")
selected_era_name = st.sidebar.selectbox("Válassz történelmi korszakot:", list(ERAS_DATA.keys()))
era = ERAS_DATA[selected_era_name]

ppp_rate = st.sidebar.number_input(
    f"1 {era['currency']} mai vásárlóereje (Ft):",
    min_value=1000,
    max_value=50000,
    value=era["ppp_rate"],
    step=500
)

st.sidebar.markdown("---")
st.sidebar.subheader("🧮 Hova tartozna egy mai jövedelem?")
test_monthly_huf = st.sidebar.slider("Tesztelt havi nettó bevétel (Ft):", 40000, 5000000, 400000, 20000)
test_annual_denarii = (test_monthly_huf * 12) / ppp_rate
st.sidebar.info(f"Ez évi **{test_annual_denarii:,.0f} {era['currency']}** vásárlóerejének felel meg.")

# --- ADATOK ELŐKÉSZÍTÉSE ---
rows = []
for t in era["tiers"]:
    pop_count = int(era["total_population"] * (t["share_pct"] / 100))
    huf_annual_min = t["denarii_min"] * ppp_rate
    huf_annual_max = t["denarii_max"] * ppp_rate
    huf_monthly_avg = (t["denarii_avg"] * ppp_rate) / 12
    rows.append({
        "Társadalmi sáv": t["tier"],
        "Rövid név": t["short"],
        "Népesség (%)": t["share_pct"],
        "Jövedelem részesedés (%)": t["income_share_pct"],
        "Becsült létszám (fő)": pop_count,
        "Háztartás mérete": t["household_size"],
        "Családfő": t["head_count"],
        "Szűk családtagok": t["family_count"],
        "Házi szolgák / rabszolgák": t["servants_count"],
        "Házon belüli eloszlás": t["intra_household_dist"],
        f"Éves nettó ({era['currency']})": f"{t['denarii_min']:,} – {t['denarii_max']:,}".replace(",", " "),
        "Mai PPP éves (M Ft)": f"{huf_annual_min/1e6:.2f} – {huf_annual_max/1e6:.2f} M Ft",
        "Mai PPP havi átlag (Ft)": int(huf_monthly_avg),
        "Tipikus szereplők": t["roles"],
        "Vagyoni helyzet": t["wealth_notes"],
        "Életszínvonal": t["living_standard"]
    })
df = pd.DataFrame(rows)

# --- FŐOLDAL ---
st.title(f"🏛️ Történelmi Társadalmi Rétegződés: {selected_era_name}")
st.markdown(era["description"])

col1, col2, col3 = st.columns(3)
subsistence_huf_monthly = (era["subsistence_annual"] * ppp_rate) / 12
col1.metric("Becsült össznépesség", f"{era['total_population']:,} fő".replace(",", " "))
col2.metric("Létminimum (5-6 fős család)", f"{era['subsistence_annual']} {era['currency']}/év", f"~{subsistence_huf_monthly:,.0f} Ft/hó PPP".replace(",", " "))
col3.metric("Létminimum alatt / határán élők", "80%", "Alsó 8 decilis")

# --- FÜLEK (TABS) A KÜLÖNBÖZŐ VIZUALIZÁCIÓKHOZ ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📐 Vagyoni olló (Lorenz & Treemap)",
    "🔺 Társadalmi piramis",
    "🗺️ Földrajzi eloszlás (Térkép)",
    "🔍 Rétegek részletes elemzése"
])

with tab1:
    c_left, c_right = st.columns(2)

    with c_left:
        st.subheader("Lorenz-görbe: A vagyoni koncentráció")
        df_sorted = df.iloc[::-1].copy()
        cum_pop = [0] + df_sorted["Népesség (%)"].cumsum().tolist()
        cum_inc = [0] + df_sorted["Jövedelem részesedés (%)"].cumsum().tolist()
        labels = ["0%"] + df_sorted["Rövid név"].tolist()

        fig_lorenz = go.Figure()
        fig_lorenz.add_trace(go.Scatter(
            x=[0, 100], y=[0, 100], mode="lines", name="Teljes egyenlőség",
            line=dict(dash="dash", color="gray")
        ))
        fig_lorenz.add_trace(go.Scatter(
            x=cum_pop, y=cum_inc, mode="lines+markers+text", name="Tényleges eloszlás",
            text=labels, textposition="top left",
            fill="tozeroy", line=dict(color="#d9534f", width=3)
        ))
        fig_lorenz.update_layout(
            xaxis_title="Népesség halmozott aránya (%)",
            yaxis_title="Összjövedelemből való részesedés (%)",
            height=450
        )
        st.plotly_chart(fig_lorenz, use_container_width=True, key="lorenz_chart")
        st.caption("Minél jobban behajlik a piros görbe a szaggatott vonal alá, annál nagyobb a szakadék a szegények és az elit között.")

    with c_right:
        st.subheader("Tégladiagram (Treemap): Létszám vs. Összvagyon")
        treemap_mode = st.radio(
            "Mit mutasson a téglalapok mérete?",
            ["Népesség létszáma (fő)", "Összjövedelemből való részesedés (%)"],
            horizontal=True
        )
        val_col = "Becsült létszám (fő)" if "létszám" in treemap_mode else "Jövedelem részesedés (%)"
        fig_tree = px.treemap(
            df,
            path=["Rövid név"],
            values=val_col,
            color="Mai PPP havi átlag (Ft)",
            color_continuous_scale="RdYlBu_r"
        )
        fig_tree.update_layout(height=410)
        st.plotly_chart(fig_tree, use_container_width=True, key="treemap_chart")

with tab2:
    st.subheader("A társadalom piramisa (Tölcsérdiagram)")
    fig_funnel = px.funnel(
        df, x="Becsült létszám (fő)", y="Társadalmi sáv",
        color="Rövid név"
    )
    fig_funnel.update_layout(showlegend=False, height=450)
    st.plotly_chart(fig_funnel, use_container_width=True, key="funnel_chart")

with tab3:
    st.subheader("Hol éltek a különböző társadalmi rétegek?")
    loc_df = pd.DataFrame(era["locations"])
    fig_map = px.scatter_map(
        loc_df, lat="lat", lon="lon", hover_name="name",
        hover_data={"tier": True, "desc": True, "lat": False, "lon": False, "size": False},
        color="tier", size="size", size_max=28,
        zoom=era["map_zoom"], center=era["map_center"],
        map_style="open-street-map", height=500
    )
    st.plotly_chart(fig_map, use_container_width=True, key="map_chart")
    for _, loc in loc_df.iterrows():
        st.markdown(f"**📍 {loc['name']} ({loc['tier']}):** {loc['desc']}")

with tab4:
    st.subheader("Társadalmi réteg részletes vizsgálata")
    selected_tier_name = st.selectbox("Válassz ki egy sávot:", df["Társadalmi sáv"])
    tier_row = df[df["Társadalmi sáv"] == selected_tier_name].iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Népességarány", f"{tier_row['Népesség (%)']}%", f"~{tier_row['Becsült létszám (fő)']:,} fő".replace(",", " "))
    c2.metric("Teljes háztartás mérete", tier_row["Háztartás mérete"])
    c3.metric(f"Éves háztartási nettó ({era['currency']})", tier_row[f"Éves nettó ({era['currency']})"])
    c4.metric("Mai PPP havi háztartási átlag", f"{tier_row['Mai PPP havi átlag (Ft)']:,} Ft/hó".replace(",", " "))

    st.markdown("#### 🏠 A háztartás belső szerkezete (Oikosz / Familia)")
    hc1, hc2, hc3 = st.columns(3)
    hc1.metric("1. Családfő (pater familias)", tier_row["Családfő"])
    hc2.metric("2. Szűk családtagok", tier_row["Szűk családtagok"])
    hc3.metric("3. Házi szolgák / rabszolgák", tier_row["Házi szolgák / rabszolgák"])
    st.caption(f"💰 **Jövedelemelosztás a házon belül:** {tier_row['Házon belüli eloszlás']}")

    st.info(f"**Tipikus foglalkozások / státusz:** {tier_row['Tipikus szereplők']}")
    st.warning(f"**Vagyoni helyzet:** {tier_row['Vagyoni helyzet']}")
    st.success(f"**Megélhetési színvonal mai szemmel:** {tier_row['Életszínvonal']}")

    st.dataframe(
        df[["Társadalmi sáv", "Népesség (%)", "Háztartás mérete", "Családfő", "Szűk családtagok", "Házi szolgák / rabszolgák", f"Éves nettó ({era['currency']})", "Mai PPP éves (M Ft)", "Mai PPP havi átlag (Ft)"]],
        use_container_width=True, hide_index=True
    )
