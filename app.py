import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Történelmi Jólét és Társadalmi Rétegződés",
    page_icon="🏛️",
    layout="wide"
)

def fmt_num(val):
    """Ezres tagolás szóközzel (pl. 1 200 000)."""
    return f"{int(round(val)):,}".replace(",", " ")

def fmt_huf_short(val):
    """Olvasható magyar rövidítés millióra és milliárdra (pl. 1,35 Mrd Ft)."""
    if val >= 1_000_000_000:
        return f"{val / 1_000_000_000:.2f} Mrd Ft".replace(".", ",")
    elif val >= 1_000_000:
        return f"{val / 1_000_000:.1f} M Ft".replace(".", ",")
    else:
        return f"{fmt_num(val)} Ft"

# --- ADATBÁZIS ---
ERAS_DATA = {
        "Izrael Királysága (Kr. e. 1000 körül – Dávid kora)": {
        "description": "Az egyesített izraeli monarchia társadalmi-gazdasági rétegződése (vaskor II. eleje): a törzsi rendszerből kialakuló királyi udvar, a hadsereg és a hódításokból befolyó adók korszaka.",
        "currency": "sékel",
        "ppp_rate": 150000,
        "subsistence_annual": 22,
        "total_population": 450000,
        "map_center": {"lat": 31.85, "lon": 35.25},
        "map_zoom": 7.4,
        "locations": [
            {
                "name": "Jeruzsálem (Dávid városa)",
                "lat": 31.7740,
                "lon": 35.2355,
                "tier": "Top 1% (Királyi udvar & Hadsereg vezetése)",
                "size": 35,
                "desc": "A jebúszitáktól elfoglalt új főváros. Itt épült fel Dávid cédrusfa palotája (tíruszi mesterekkel), itt őrizték a szövetség ládáját, és ide folytak be a meghódított népek hadisarcai."
            },
            {
                "name": "Hebron (Júda)",
                "lat": 31.5326,
                "lon": 35.0998,
                "tier": "Top 1–10% (Korábbi székhely & Törzsi vezetők)",
                "size": 24,
                "desc": "Dávid első királyi székhelye (7,5 évig), a júdabeli törzsi arisztokrácia és a papi városok egyik központja."
            },
            {
                "name": "Mahanaim (Gileád / Jordánon túl)",
                "lat": 32.1850,
                "lon": 35.6850,
                "tier": "Top 2–10% (Királyhű tartományi birtokosok)",
                "size": 22,
                "desc": "Gazdag mezőgazdasági és állattartó központ, ahol az olyan tehetős földbirtokosok, mint Barzillaj, egy egész királyi udvart és sereget el tudtak látni élelemmel (2Sám 17,27–29)."
            },
            {
                "name": "Betlehem (Júda)",
                "lat": 31.7054,
                "lon": 35.2024,
                "tier": "6–9. decilis (Önellátó falusi klánok)",
                "size": 18,
                "desc": "Dávid szülőfaluja (Isai háza). Tipikus vaskori hegyvidéki település teraszos földműveléssel, szőlővel és juhnyájakkal."
            },
            {
                "name": "Lódebár (Gileád)",
                "lat": 32.5500,
                "lon": 35.7200,
                "tier": "1–2. decilis & Kitaszítottak menedéke",
                "size": 15,
                "desc": "Félreeső település, ahol Saul nyomorék unokája, Mefibóset is meghúzódott, mielőtt Dávid a királyi asztalhoz emelte (2Sám 9,4–7)."
            }
        ],
        "characters": [
            {
                "name": "Dávid király (és a királyi udvar)",
                "tier": "Top 1%",
                "job": "Izrael és Júda királya",
                "household_size": "300–600+ fő",
                "household_avg": 450,
                "denarii_year": 120000,
                "wealth_denarii": "1 500 000+ sékel",
                "wealth_desc": "Királyi birtokok, kereskedelmi monopóliumok, a meghódított népek (Moáb, Edóm, Arám, Ammón) adói, valamint hatalmas arany-, ezüst- és rézkészlet a későbbi Templom építésére.",
                "scripture": "2Sámuel 5,11–12; 8,1–14; 1Krónika 22,14"
            },
            {
                "name": "Joáb (és a főhadvezérek – Abisai, Benája)",
                "tier": "Top 1%",
                "job": "Főhadvezér és a királyi testőrség (kerétiek, pelétiek) parancsnokai",
                "household_size": "40–80 fő",
                "household_avg": 60,
                "denarii_year": 15000,
                "wealth_denarii": "120 000 sékel",
                "wealth_desc": "Jeruzsálemi előkelő házak, vidéki földbirtokok (2Sám 14,30), jelentős részesedés a háborús zsákmányból és fegyveres kíséret.",
                "scripture": "2Sámuel 8,16–18; 14,30"
            },
            {
                "name": "Cádók és Abjátár főpapok",
                "tier": "Top 1%",
                "job": "Főpapok (a szentély és a szövetség ládájának vezetői)",
                "household_size": "30–50 fő",
                "household_avg": 40,
                "denarii_year": 10000,
                "wealth_denarii": "80 000 sékel",
                "wealth_desc": "Papi városok birtokai, az áldozati rendszerből és tizedekből befolyó részesedés, jeruzsálemi rezidencia.",
                "scripture": "2Sámuel 8,17; 15,24–29"
            },
            {
                "name": "Barzillaj, a gileádi (Mahanaim)",
                "tier": "Top 2–10%",
                "job": "Nagybirtokos nemes (Gileád tartomány)",
                "household_size": "50–100 fő",
                "household_avg": 75,
                "denarii_year": 4500,
                "wealth_denarii": "45 000 sékel",
                "wealth_desc": "Óriási gabonaföldek, olajfaligetek és nyájak; saját raktáraiból több ezer katonát látott el ágyakkal, búzával, árpával, mézzel és sajttal.",
                "scripture": "2Sámuel 17,27–29; 19,32"
            },
            {
                "name": "Nábál és Abigail (Kármel / Maón)",
                "tier": "Top 2–10%",
                "job": "Nagyállattartó földbirtokos család",
                "household_size": "40–60 fő",
                "household_avg": 50,
                "denarii_year": 3200,
                "wealth_denarii": "30 000 sékel",
                "wealth_desc": "3 000 juh és 1 000 kecske, hatalmas birtok, sok pásztor és szolgálólány (Abigail egyetlen alkalommal 200 kenyeret, 5 juhot és 200 aszalt fügét vitt ajándékba).",
                "scripture": "1Sámuel 25,2–3; 25,18"
            },
            {
                "name": "Ahitófel (királyi főtanácsos – Gíló)",
                "tier": "Top 2–10%",
                "job": "Királyi főtanácsos és földbirtokos arisztokrata",
                "household_size": "20–30 fő",
                "household_avg": 25,
                "denarii_year": 1800,
                "wealth_denarii": "15 000 sékel",
                "wealth_desc": "Gílói családi birtok, szántóföldek, szolgák és jeruzsálemi udvari rezidencia.",
                "scripture": "2Sámuel 15,12; 16,23; 17,23"
            },
            {
                "name": "Nátán próféta (Jeruzsálem)",
                "tier": "6–9. decilis",
                "job": "Udvari próféta és királyi tanácsadó",
                "household_size": "5–8 fő",
                "household_avg": 6,
                "denarii_year": 140,
                "wealth_denarii": "1 000 sékel",
                "wealth_desc": "Szerényebb jeruzsálemi lakóház és biztos megélhetés a királyi udvar környezetében, de nagy földbirtokok és luxusvagyon nélkül.",
                "scripture": "2Sámuel 7,2–17; 12,1–15; 1Királyok 1,22–27"
            },

            {
                "name": "Hittita Úriás (és a 'Harmincak' elit katonái)",
                "tier": "Top 2–10%",
                "job": "Elit katonatiszt (Dávid testőrségének tagja)",
                "household_size": "6–10 fő",
                "household_avg": 8,
                "denarii_year": 600,
                "wealth_denarii": "4 000 sékel",
                "wealth_desc": "Kőház közvetlenül a jeruzsálemi királyi palota mellett (2Sám 11,2; 11,9), házi szolgák, tiszti zsold és zsákmányrészesedés.",
                "scripture": "2Sámuel 11,2–11; 23,39"
            },
            {
                "name": "Isai családja (Dávid apja – Betlehem)",
                "tier": "6–9. decilis",
                "job": "Önellátó falusi gazdálkodó és juhász család",
                "household_size": "12–16 fő",
                "household_avg": 14,
                "denarii_year": 110,
                "wealth_denarii": "650 sékel",
                "wealth_desc": "Betlehemi családi ház, szántóföldek, szőlő és kisebb juhnyáj; 8 fiúgyermek és lányok népes nagycsaládja.",
                "scripture": "1Sámuel 16,1–11; 17,12–15"
            },
            {
                "name": "Sorozott izraeli gyalogos katona / kisparaszt",
                "tier": "6–9. decilis",
                "job": "Kisbirtokos földműves (időszakos hadkötelezettséggel)",
                "household_size": "5–7 fő",
                "household_avg": 6,
                "denarii_year": 45,
                "wealth_denarii": "220 sékel",
                "wealth_desc": "Örökölt családi földparcella (nahalá), néhány kecske/juh, egyszerű kő- vagy vályogház.",
                "scripture": "1Sámuel 8,11–15; 2Sámuel 20,1"
            },
            {
                "name": "Napszámos arató és béres pásztor",
                "tier": "3–5. decilis",
                "job": "Föld nélküli idénymunkás / béres",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 20,
                "wealth_denarii": "25 sékel",
                "wealth_desc": "Nincs örökölt földje; a tehetős gazdák (mint Nábál vagy Boáz) aratásán dolgozott napi élelemért és csekély ezüstbérért.",
                "scripture": "3Mózes 19,13; 1Sámuel 25,11"
            },
            {
                "name": "Mefibóset (Lódebárban, felemelése előtt)",
                "tier": "1. decilis",
                "job": "Munkaképtelen, mindkét lábára béna árva",
                "household_size": "1–2 fő",
                "household_avg": 2,
                "denarii_year": 10,
                "wealth_denarii": "0 sékel (felemelése előtt)",
                "wealth_desc": "Saul házának bukása után minden birtokát elveszítette, és mások kegyelméből tengődött Lódebárban – amíg Dávid vissza nem adta neki Saul földjeit (és ezzel visszakerült a Top 2–10%-ba!).",
                "scripture": "2Sámuel 4,4; 9,3–10"
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Királyi udvar, főhadvezérek, főpapok)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 36.0,
                "household_size": "30–600+ fő",
                "head_count": "1 fő (király / fővezér / főpap)",
                "family_count": "8–35 fő (királyi/főúri családtagok)",
                "servants_count": "25–500+ fő (testőrök, szolgák, udvaroncok)",
                "intra_household_dist": "A meghódított népek hadisarcai és a királyi birtokok jövedelme a királyi kincstárba és a fővezérek kezébe fut össze; az udvartartás és a testőrség (kerétiek, pelétiek) kiemelt ellátást kap, míg a hatalmas felesleg az uralkodói elitnél halmozódik fel.",
                "denarii_min": 8000,
                "denarii_max": 120000,
                "denarii_avg": 25000,
                "roles": "Dávid király és udvara, a főhadvezérek (Joáb, Abisai, Benája), a főpapok (Cádók, Abjátár) és a legfőbb királyi tanácsosok.",
                "wealth_notes": "Jeruzsálemi cédrusfa paloták, királyi uradalmak, hadizsákmányból származó arany-, ezüst- és rézkészletek, a Templomra félretett kincstár.",
                "living_standard": "Királyi és főúri bőség (mai PPP-n havi 100 millió – 1,5 milliárd Ft háztartási szint); a monarchia kialakulásával létrejött új csúcselit."
            },
            {
                "tier": "Top 2–10% (Törzsi vezetők, nagybirtokosok, elit tisztek)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 28.0,
                "household_size": "10–80 fő",
                "head_count": "1 fő",
                "family_count": "5–12 fő",
                "servants_count": "5–65 fő (pásztorok, szolgák, fegyveresek)",
                "intra_household_dist": "A családfő irányítja a birtokot vagy katonai egységet; a családtagok kényelmes kőházban élnek; a szolgák és pásztorok teljes ellátást kapnak.",
                "denarii_min": 300,
                "denarii_max": 5000,
                "denarii_avg": 1200,
                "roles": "Tartományi nagybirtokosok (Barzillaj, Nábál), a 'Harmincak' elit katonatisztjei (hittita Úriás), királyi írnokok, kancellárok és törzsi vének.",
                "wealth_notes": "Több ezer fős juh- és kecskenyájak, nagy szántóföldek, olajfaligetek, városi kőházak Jeruzsálemben és a vidéki központokban.",
                "living_standard": "Jómódú elit (mai PPP-n havi 3,7 – 62 millió Ft); képesek voltak egész katonai egységeket is ellátni saját készleteikből."
            },
            {
                "tier": "6–9. decilis (Önellátó falusi nagycsaládok, kisparasztok)",
                "short": "6–9. decilis",
                "share_pct": 40.0,
                "income_share_pct": 23.0,
                "household_size": "5–12 fő",
                "head_count": "1 fő (bét áv családfő)",
                "family_count": "4–11 fő (többgenerációs nagycsalád)",
                "servants_count": "0 fő",
                "intra_household_dist": "A bibliai 'bét áv' (atyai ház) keretében több generáció él és dolgozik együtt a közös örökségföldön (nahalá); nincsenek szolgák, a megtermelt javak a nagycsalád közös megélhetését fedezik.",
                "denarii_min": 30,
                "denarii_max": 140,
                "denarii_avg": 65,
                "roles": "Önellátó izraeli földművesek és pásztorok (pl. Isai családja Betlehemben), falusi kézművesek, léviták a vidéki városokban.",
                "wealth_notes": "Elidegeníthetetlen családi földparcella, teraszos szőlő- és olajfakert, kisebb juhnyáj, falusi kőház.",
                "living_standard": "Stabil, önellátó vidéki megélhetés (mai PPP-n havi 375 ezer – 1,75 millió Ft nagycsaládonként); ez alkotta Izrael gazdasági és katonai gerincét."
            },
            {
                "tier": "3–5. decilis (Kisparcellás gazdák, szerződéses béresek)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 9.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nincsenek szolgák; a család minden tagja kemény fizikai munkát végez, a jövedelem szinte teljes egészében alapvető élelemre (árpa, búza, hüvelyesek) és ruházatra megy.",
                "denarii_min": 18,
                "denarii_max": 29,
                "denarii_avg": 23,
                "roles": "Kisebb hozamú hegyvidéki parcellák művelői, állandó béres pásztorok, kézműves segédek.",
                "wealth_notes": "Kicsi vályogház, alapvető szerszámok, 1-2 kecske vagy szamár; tartalékuk minimális volt.",
                "living_standard": "Létminimum körüli megélhetés (mai PPP-n havi 225 – 360 ezer Ft 5 főre); egy rossz termés vagy háborús pusztítás azonnal eladósodáshoz vezetett."
            },
            {
                "tier": "2. decilis (Föld nélküli idénymunkások, szegény özvegyek)",
                "short": "2. decilis",
                "share_pct": 10.0,
                "income_share_pct": 3.0,
                "household_size": "2–4 fő",
                "head_count": "1 fő",
                "family_count": "1–3 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Földjét vesztett vagy csonka családok; csak aratáskor és szüretkor jutnak biztosabb keresethez.",
                "denarii_min": 10,
                "denarii_max": 17,
                "denarii_avg": 13,
                "roles": "Alkalmi napszámos aratók, elszegényedett özvegyek, jövevények (gér), akiknek nem volt örökségföldjük.",
                "wealth_notes": "Gyakorlatilag nincs vagyonuk; az ószövetségi törvények által előírt tallózási jogból (a földek szélén hagyott termésből) egészítették ki a megélhetésüket.",
                "living_standard": "Állandó létbizonytalanság (mai PPP-n havi 125 – 210 ezer Ft); gyakori volt az eladósodás miatti ideiglenes adósszolgaság."
            },
            {
                "tier": "1. decilis – Alsó 10% (Munkaképtelen betegek, árvák, koldusok)",
                "short": "1. decilis",
                "share_pct": 10.0,
                "income_share_pct": 1.0,
                "household_size": "1–2 fő",
                "head_count": "1 fő",
                "family_count": "0–1 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Családi védőhálón kívül rekedt egyének, akik a közösségi szolidaritásra és az ószövetségi szegénygondozási előírásokra (harmadik évi tized) szorultak.",
                "denarii_min": 4,
                "denarii_max": 9,
                "denarii_avg": 6,
                "roles": "Munkaképtelen bénák (mint Mefibóset a felemelése előtt), vakok, magukra maradt árvák, idős, támasz nélküli özvegyek.",
                "wealth_notes": "Nulla vagyon (egyetlen felsőruha); a közösség és a helyi szentélyek támogatásából tartották fenn magukat.",
                "living_standard": "Puszta túlélés (mai PPP-n havi 50 – 110 ezer Ft); Dávid uralkodása idején a királyi gondoskodás (pl. Mefibóset esete) mintaként szolgált a kiszolgáltatottak védelmére."
            }
        ]
    },
   
    "Kánaán és Szodoma (Kr. e. 1900 körül – Ábrahám kora)": {
        "description": "A középső bronzkor társadalmi-gazdasági viszonyai Kánaánban és a Jordán-síkság városállamaiban (Szodoma és Gomorra) – a félnomád nagycsaládi klán és a városi elit összehasonlítása.",
        "currency": "sékel",
        "ppp_rate": 180000,
        "subsistence_annual": 18,
        "total_population": 300000,
        "map_center": {"lat": 31.65, "lon": 35.30},
        "map_zoom": 7.8,
        "locations": [
            {
                "name": "Hebron (Mamré tölgyese)",
                "lat": 31.5326,
                "lon": 35.0998,
                "tier": "Top 1% (Félnomád törzsfő – Ábrahám)",
                "size": 32,
                "desc": "Ábrahám fő táborhelye. Itt vásárolta meg 400 sékel ezüstért a makpélai barlangot. Több ezer fős állatállományával és 318 fegyveres szolgájával a térség egyik legerősebb hatalmi tényezője volt."
            },
            {
                "name": "Szodoma (Jordán-síkság / Holt-tenger déli része)",
                "lat": 31.1200,
                "lon": 35.4200,
                "tier": "Top 1–10% (Városi elit & Lót háztartása)",
                "size": 30,
                "desc": "Vízben bővelkedő, rendkívül gazdag kereskedőváros ('mint az Úr kertje' – 1Móz 13,10). Lót itt telepedett le, és a városkapuban ülő előkelő bírák/vezetők közé emelkedett (1Móz 19,1)."
            },
            {
                "name": "Gomorra (Jordán-síkság)",
                "lat": 31.2500,
                "lon": 35.4800,
                "tier": "Top 1–10% (Kereskedő városállam)",
                "size": 25,
                "desc": "Szodoma szövetséges testvérvárosa (királya Birsá), amely a Holt-tenger környéki só-, bitumenszurok- és balzsamkereskedelemből gazdagodott meg."
            },
            {
                "name": "Sálem / Jeruzsálem (Melkisédek)",
                "lat": 31.7767,
                "lon": 35.2345,
                "tier": "Top 1% (Pap-királyi udvar)",
                "size": 24,
                "desc": "Megerősített hegyvidéki városállam, ahol Melkisédek király és pap uralkodott; Ábrahám itt adott tizedet a zsákmányból (1Móz 14,18–20)."
            },
            {
                "name": "Beér-Seba (Negev pereme)",
                "lat": 31.2518,
                "lon": 34.7913,
                "tier": "Top 1% & Pásztorklánok",
                "size": 22,
                "desc": "Fontos kút- és legelőövezet a sivatag határán, ahol Ábrahám és Abimelek gerári király szövetséget kötött a vízkészletek használatáról (1Móz 21,25–32)."
            }
        ],
        "characters": [
            {
                "name": "Ábrahám és Sára (és háza népe)",
                "tier": "Top 1%",
                "job": "Félnomád nagycsaládi törzsfő ('fejedelem közöttünk' – 1Móz 23,6)",
                "household_size": "1 000 – 1 200 fő",
                "household_avg": 1100,
                "denarii_year": 25000,
                "wealth_denarii": "250 000+ sékel",
                "wealth_desc": "Több tízezer juh és marha, nagy mennyiségű ezüst és arany (1Móz 13,2), tevecserdák, valamint 318 házában született fegyveres szolga és családjaik. Egyetlen sírhelyért 400 sékel ezüstöt (~72 M Ft) fizetett készpénzben.",
                "scripture": "1Mózes 13,2; 14,14; 23,6–16; 24,35"
            },

            {
                "name": "Bera, Szodoma királya (és udvara)",
                "tier": "Top 1%",
                "job": "Városállami uralkodó (Szodoma)",
                "household_size": "80–150 fő",
                "household_avg": 110,
                "denarii_year": 6000,
                "wealth_denarii": "50 000 sékel",
                "wealth_desc": "Városi palota, kincstár, adó- és vámbevételek, a bitumenbányák és a kereskedelmi útvonalak feletti ellenőrzés.",
                "scripture": "1Mózes 14,2; 14,17–24"
            },
            {
                "name": "Melkisédek (Sálem királya)",
                "tier": "Top 1%",
                "job": "Városállami király és a Magasságos Isten papja",
                "household_size": "50–100 fő",
                "household_avg": 75,
                "denarii_year": 4500,
                "wealth_denarii": "35 000 sékel",
                "wealth_desc": "Sálem erődített városa, királyi birtokok, raktárak (kenyérrel és borral vendégelte meg Ábrahám seregét) és tizedbevételek.",
                "scripture": "1Mózes 14,18–20"
            },
            {
                "name": "Efron, a hettita (Hebron)",
                "tier": "Top 2–10%",
                "job": "Városi előkelő és nagybirtokos (Hebron)",
                "household_size": "20–35 fő",
                "household_avg": 28,
                "denarii_year": 1200,
                "wealth_denarii": "12 000 sékel",
                "wealth_desc": "Több mező, olajfaliget és sziklasír Makpélában; egyetlen eladásból 400 sékel ezüstöt (mai PPP-n ~72 M Ft) kapott készpénzben.",
                "scripture": "1Mózes 23,8–16"
            },
            {
                "name": "Lót és családja (Szodoma)",
                "tier": "Top 2–10%",
                "job": "Jómódú nagyállattartó, később szodomai városi elöljáró",
                "household_size": "15–30 fő",
                "household_avg": 22,
                "denarii_year": 1100,
                "wealth_denarii": "9 500 sékel",
                "wealth_desc": "Kezdetben hatalmas juh- és marhanyájak és sátrak (1Móz 13,5), később saját kőház Szodomában; a városkapuban ülő bírák egyike volt (1Móz 19,1). Szodoma pusztulásakor mindenét elveszítette.",
                "scripture": "1Mózes 13,5–12; 19,1–3; 19,30"
            },
            {
                "name": "Eliézer (Ábrahám damaszkuszi intézője)",
                "tier": "Top 2–10%",
                "job": "Főintéző / vagyonkezelő (Ábrahám háznépének feje)",
                "household_size": "6–10 fő",
                "household_avg": 8,
                "denarii_year": 450,
                "wealth_denarii": "2 500 sékel",
                "wealth_desc": "Bár jogilag szolga volt, ő kezelte Ábrahám teljes vagyonát; egyetlen útra 10 megrakott tevét és arany ékszereket vitt magával.",
                "scripture": "1Mózes 15,2; 24,2–10"
            },
            {
                "name": "Szodomai városi polgár / kézműves",
                "tier": "6–9. decilis",
                "job": "Önálló városi kézműves, kereskedő vagy szőlősgazda",
                "household_size": "5–7 fő",
                "household_avg": 6,
                "denarii_year": 60,
                "wealth_denarii": "350 sékel",
                "wealth_desc": "Városi vályog- vagy kőház, műhely, kisebb szőlő- vagy datolyakert a termékeny Jordán-völgyben.",
                "scripture": "1Mózes 13,10; Ezékiel 16,49"
            },
            {
                "name": "Ábrahám fegyveres pásztora (318 fő egyike)",
                "tier": "6–9. decilis",
                "job": "Házban született pásztor és fegyveres kísérő",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 45,
                "wealth_denarii": "150 sékel",
                "wealth_desc": "Saját sátor, teljes ellátás (hús, tej, gabona), fegyverzet és a klán teljes védelme – sokkal biztonságosabb élet, mint a szegény városi szabadoké.",
                "scripture": "1Mózes 14,14; 17,27"
            },
            {
                "name": "Kánaáni béres / napszámos pásztor",
                "tier": "3–5. decilis",
                "job": "Szerződéses pásztor vagy aratómunkás",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 18,
                "wealth_denarii": "30 sékel",
                "wealth_desc": "Nincs saját földje vagy nyája; évi ~10–18 sékel ezüst vagy természetbeni bér, egyetlen köpeny és bot.",
                "scripture": "1Mózes 30,28–33"
            },
            {
                "name": "Hágár és Ismáel (kiűzetésük után a pusztában)",
                "tier": "1. decilis",
                "job": "Magára maradt egykori szolgálólány és gyermeke",
                "household_size": "2 fő",
                "household_avg": 2,
                "denarii_year": 8,
                "wealth_denarii": "2 sékel",
                "wealth_desc": "Csak egy kenyér és egy tömlő víz (1Móz 21,14) – a védett nagycsaládi klánból kikerülve az azonnali éhenhalás szélére kerültek, amíg Ismáel vadásszá nem vált.",
                "scripture": "1Mózes 21,14–20"
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Városállami királyok & Félnomád törzsfők)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 38.0,
                "household_size": "80–1 200 fő",
                "head_count": "1 fő (pátriárka / király)",
                "family_count": "5–25 fő (feleségek, gyermekek)",
                "servants_count": "75–1 100+ fő (fegyveres pásztorok, szolgák)",
                "intra_household_dist": "A törzsfő (Ábrahám) vagy király (Bera) kezében van a teljes nyáj- és ezüstvagyon; de a félnomád klánban a 318 fegyveres szolga és családjaik is védelmet és bőséges élelmet kapnak, míg a városállamokban az adók a királyi palotába folynak.",
                "denarii_min": 4000,
                "denarii_max": 12000,
                "denarii_avg": 7000,
                "roles": "Félnomád nagycsaládi törzsfők (Ábrahám), városállami királyok (Szodoma, Gomorra, Sálem, Gerár királyai).",
                "wealth_notes": "Több ezer juh és marha, karavánnyi tevék és szamarak, mérlegen mért ezüst- és aranykészletek, erődített városok vagy legelőterületek.",
                "living_standard": "Fejedelmi hatalom és bőség (mai PPP-n havi 60–180 millió Ft háztartási érték); saját haderővel (318 fő) rendelkeztek."
            },
            {
                "tier": "Top 2–10% (Városi előkelők, nagybirtokosok, főintézők)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 27.0,
                "household_size": "15–35 fő",
                "head_count": "1 fő",
                "family_count": "5–10 fő",
                "servants_count": "10–25 fő",
                "intra_household_dist": "A családfő irányítja a birtokot és a kereskedelmet; a szűk család kőházban, kényelemben él; a házi szolgák és pásztorok kosztot és szállást kapnak.",
                "denarii_min": 350,
                "denarii_max": 2000,
                "denarii_avg": 900,
                "roles": "Városi bírák és vének (Lót Szodomában), földbirtokos nemesek (Efron, a hettita), nagykereskedők, főintézők (Eliézer).",
                "wealth_notes": "Többszintes városi kőházak (1Móz 19,2–3), szántóföldek, olajfaligetek, több száz fős nyájak és ezüsttartalék.",
                "living_standard": "Jómódú elit (mai PPP-n havi 5–30 millió Ft); Szodomában a bőség és a gondtalan jólét jellemezte őket (Ezékiel 16,49)."
            },
            {
                "tier": "6–9. decilis (Városi polgárok & Klánon belüli pásztorok)",
                "short": "6–9. decilis",
                "share_pct": 40.0,
                "income_share_pct": 22.0,
                "household_size": "4–7 fő",
                "head_count": "1 fő",
                "family_count": "3–6 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nincsenek saját szolgáik; a városi kézművesek önálló műhelyben dolgoznak, míg a nagy klánokhoz tartozó pásztorcsaládok a pátriárka védelme és ellátása alatt élnek.",
                "denarii_min": 35,
                "denarii_max": 120,
                "denarii_avg": 65,
                "roles": "Szodomai kézművesek, szőlő- és datolyatermesztők, valamint az olyan nagy klánok fegyveres pásztorai, mint Ábrahám 318 szolgája.",
                "wealth_notes": "Egyszerű városi ház vagy sátor, szerszámok, néhány kecske/juh; a klán tagjainál a közösségi védőháló pótolta a magántulajdont.",
                "living_standard": "Stabil megélhetés (mai PPP-n havi 525 ezer – 1,8 millió Ft); a termékeny Jordán-völgyben és Ábrahám táborában nem volt éhezés."
            },
            {
                "tier": "3–5. decilis (Szabad béresek, kisparasztok, földművesek)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 9.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nincsenek szolgák; az egész család (beleértve a gyermekeket is) a földeken vagy a nyájak mellett dolgozik a napi betevőért.",
                "denarii_min": 16,
                "denarii_max": 34,
                "denarii_avg": 24,
                "roles": "Független kánaáni kisparasztok, szerződéses béres pásztorok, idénymunkások.",
                "wealth_notes": "Kicsi vályogház, alapvető agyagedények és szerszámok; tartalékuk alig volt, egy aszályos év (mint 1Móz 12,10) azonnal menekülésre kényszerítette őket.",
                "living_standard": "Létminimum körüli megélhetés (mai PPP-n havi 240–510 ezer Ft 5 főre); kiszolgáltatottak az időjárásnak és a városállamok háborúinak."
            },
            {
                "tier": "2. decilis (Eladósodott szegények, elszegényedett özvegyek)",
                "short": "2. decilis",
                "share_pct": 10.0,
                "income_share_pct": 3.0,
                "household_size": "2–4 fő",
                "head_count": "1 fő",
                "family_count": "1–3 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Csonka családok vagy adósságba süllyedt kis háztartások; nincs védőhálójuk.",
                "denarii_min": 9,
                "denarii_max": 15,
                "denarii_avg": 12,
                "roles": "Alkalmi munkások, hadifogságból visszatért kisemmizettek, elszegényedett városi özvegyek.",
                "wealth_notes": "Gyakorlatilag nulla vagyon; gyakran adósrabszolgaságba kényszerültek a városi elitnél.",
                "living_standard": "Állandó éhezés közeli állapot (mai PPP-n havi 135–225 ezer Ft); Szodomában a gazdag elit nem segítette őket (Ezékiel 16,49)."
            },
            {
                "tier": "1. decilis – Alsó 10% (Kitaszítottak, magányos koldusok)",
                "short": "1. decilis",
                "share_pct": 10.0,
                "income_share_pct": 1.0,
                "household_size": "1–2 fő",
                "head_count": "1 fő",
                "family_count": "0–1 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Klánon és városi védelmen kívül rekedt egyének; a bronzkori városállamokban még nem létezett a későbbi zsinagógai szegénygondozás.",
                "denarii_min": 3,
                "denarii_max": 8,
                "denarii_avg": 5,
                "roles": "Klánból kiűzött személyek (mint Hágár és Ismáel a pusztában), magukra maradt betegek, vakok, háborús menekültek.",
                "wealth_notes": "Egyetlen köpeny és vizes tömlő; a törzsi/családi közösségen kívül az életben maradás esélye minimális volt.",
                "living_standard": "Közvetlen életveszély (mai PPP-n havi 45–120 ezer Ft); Ezékiel próféta szerint Szodoma fő bűne éppen az volt, hogy a bőség közepette sem támogatta a szegényt és a nyomorultat."
            }
        ]
    },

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
        "characters": [
            {
                "name": "Heródes Antipász",
                "tier": "Top 1%",
                "job": "Galilea és Perea negyedes fejedelme",
                "household_size": "100–200+ fő",
                "household_avg": 150,
                "denarii_year": 1200000,
                "wealth_denarii": "10 000 000+ dénár",
                "wealth_desc": "Tiberiasi és machaerusi paloták, királyi birtokok, évi ~200 talentum adóbevétel.",
                "scripture": "Márk 6,14–29; Lukács 23,7"
            },
            {
                "name": "Kajafás főpap (és háztartása)",
                "tier": "Top 1%",
                "job": "Hivatalban lévő főpap (a Szanhedrin elnöke)",
                "household_size": "25–40 fő",
                "household_avg": 30,
                "denarii_year": 120000,
                "wealth_denarii": "1 000 000 dénár",
                "wealth_desc": "Jeruzsálemi főpapi palota a Felsővárosban, vidéki földbirtokok, a templomi áldozati rendszerből származó részesedés.",
                "scripture": "Máté 26,3; János 18,13–24"
            },
            {
                "name": "Arimátiai József",
                "tier": "Top 1%",
                "job": "A Nagytanács (Szanhedrin) tagja, nagybirtokos",
                "household_size": "15–20 fő",
                "household_avg": 17,
                "denarii_year": 85000,
                "wealth_denarii": "850 000 dénár",
                "wealth_desc": "Jeruzsálemi előkelő rezidencia, saját sziklába vájt új sírbolt és kert közvetlenül a városfal mellett.",
                "scripture": "Máté 27,57–60; Márk 15,43"
            },
            {
                "name": "Nikodémus",
                "tier": "Top 1%",
                "job": "Farizeus vezető, a Nagytanács (Szanhedrin) tagja",
                "household_size": "12–18 fő",
                "household_avg": 15,
                "denarii_year": 75000,
                "wealth_denarii": "750 000 dénár",
                "wealth_desc": "Előkelő jeruzsálemi háztartás, földbirtokok; egyetlen alkalommal 100 font (~32 kg) méregdrága mirhát és aloét vásárolt.",
                "scripture": "János 3,1; János 19,39"
            },
            {
                "name": "Filémon (és háztartása – Kolossé)",
                "tier": "Top 2–10%",
                "job": "Gazdag kis-ázsiai földbirtokos / vállalkozó",
                "household_size": "12–18 fő",
                "household_avg": 15,
                "denarii_year": 20000,
                "wealth_denarii": "180 000 dénár",
                "wealth_desc": "Nagy városi ház (ahol a gyülekezet is elfért), több rabszolga (köztük Onézimosz), vendégszobák.",
                "scripture": "Filemon 1–2; 16; 22"
            },
            {
                "name": "Zakeus",
                "tier": "Top 2–10%",
                "job": "Jerikói fővámszedő",
                "household_size": "8–12 fő",
                "household_avg": 10,
                "denarii_year": 15000,
                "wealth_denarii": "120 000 dénár",
                "wealth_desc": "Többszintes városi kőház, jelentős készpénz- és ingóságvagyon (már a fele is hatalmas összeg volt).",
                "scripture": "Lukács 19,1–10"
            },
            {
                "name": "Lídia (Thiatira / Filippi)",
                "tier": "Top 2–10%",
                "job": "Bíborárus luxuskereskedő, háztartásfő",
                "household_size": "8–12 fő",
                "household_avg": 10,
                "denarii_year": 12000,
                "wealth_denarii": "95 000 dénár",
                "wealth_desc": "Tágas filippi ház, amely az egész missziós csapatot (Pál, Silás, Timóteus, Lukács) befogadta; saját szolgák és üzleti tőke.",
                "scripture": "ApCsel 16,14–15; 40"
            },
            {
                "name": "Jóhanna (Khúza felesége)",
                "tier": "Top 2–10%",
                "job": "Heródes vagyonkezelőjének felesége",
                "household_size": "6–10 fő",
                "household_avg": 8,
                "denarii_year": 8000,
                "wealth_denarii": "60 000 dénár",
                "wealth_desc": "Saját rendelkezésű pénz- és ékszervagyon, amelyből Jézus szolgálatát finanszírozta.",
                "scripture": "Lukács 8,3"
            },
            {
                "name": "Kornéliusz",
                "tier": "Top 2–10%",
                "job": "Római százados (centurio) Cezáreában",
                "household_size": "10–15 fő",
                "household_avg": 12,
                "denarii_year": 4500,
                "wealth_denarii": "35 000 dénár",
                "wealth_desc": "Tiszti zsold, házi szolgák és katonák, megtakarítások, rendszeres nagy összegű adományok.",
                "scripture": "ApCsel 10,1–4"
            },
            {
                "name": "Zebedeus családja (Jakab és János)",
                "tier": "Top 2–10%",
                "job": "Halászvállalkozó család (Kapernaum)",
                "household_size": "8–10 fő",
                "household_avg": 9,
                "denarii_year": 2200,
                "wealth_denarii": "18 000 dénár",
                "wealth_desc": "Több halászhajó, hálók, saját kőház, alkalmazott napszámosok; Jánosnak jeruzsálemi főpapi kapcsolatai is voltak.",
                "scripture": "Márk 1,19–20; János 18,15"
            },
            {
                "name": "Aquila és Priscilla",
                "tier": "6–9. decilis",
                "job": "Önálló sátorkészítő / bőrműves házaspár",
                "household_size": "2–4 fő",
                "household_avg": 3,
                "denarii_year": 950,
                "wealth_denarii": "8 500 dénár",
                "wealth_desc": "Saját kézműves műhely több városban, utazási tőke, házi gyülekezet befogadására alkalmas lakás.",
                "scripture": "ApCsel 18,1–3; Róma 16,3–5"
            },
            {
                "name": "Máté (Lévi) családja",
                "tier": "6–9. decilis",
                "job": "Helyi vámszedő (Kapernaum)",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 620,
                "wealth_denarii": "4 000 dénár",
                "wealth_desc": "Saját tágasabb ház, amelyben nagyobb vendégséget tudott rendezni; biztos készpénzbevétel.",
                "scripture": "Lukács 5,27–29"
            },
            {
                "name": "Lázár, Márta és Mária családja",
                "tier": "6–9. decilis",
                "job": "Kisbirtokos gazdálkodó testvérek (Betánia)",
                "household_size": "3 fő",
                "household_avg": 3,
                "denarii_year": 600,
                "wealth_denarii": "5 500 dénár",
                "wealth_desc": "Kőház vendégszobával, kisebb földterület, saját családi sziklasír, 300 dénár értékű drága nárdusolaj.",
                "scripture": "Lukács 10,38; János 11–12"
            },
            {
                "name": "Jézus családja (József, Mária, testvérek)",
                "tier": "6–9. decilis",
                "job": "Önálló ács / építőmester család (Názáret)",
                "household_size": "7–8 fő",
                "household_avg": 7.5,
                "denarii_year": 450,
                "wealth_denarii": "2 500 dénár",
                "wealth_desc": "Egyszerű falusi kőház, ácsműhely és szerszámok; 7-8 fős nagycsalád puritán, de stabil megélhetése.",
                "scripture": "Márk 6,3; Máté 13,55–56; Lukács 2,24"
            },
            {
                "name": "Péter és András családja",
                "tier": "6–9. decilis",
                "job": "Önálló halászcsalád (Betsaida / Kapernaum)",
                "household_size": "5–7 fő",
                "household_avg": 6,
                "denarii_year": 420,
                "wealth_denarii": "2 800 dénár",
                "wealth_desc": "Többgenerációs családi ház Kapernaumban (Péter felesége és anyósa is ott élt), saját bárka és hálók.",
                "scripture": "Márk 1,16–30; 1Korinthus 9,5"
            },
            {
                "name": "Fülöp és Natánael családjai",
                "tier": "6–9. decilis",
                "job": "Galileai kisbirtokosok / halászok (Betsaida, Kána)",
                "household_size": "5–6 fő",
                "household_avg": 5.5,
                "denarii_year": 400,
                "wealth_denarii": "2 400 dénár",
                "wealth_desc": "Saját falusi lakóház és kisebb gyümölcsös / fügefás udvar (János 1,48), önellátó családi gazdaság.",
                "scripture": "János 1,44–49; János 21,2"
            },
            {
                "name": "Zakariás és Erzsébet családja",
                "tier": "3–5. decilis",
                "job": "Vidéki pap és felesége (Júdea hegyvidéke)",
                "household_size": "3 fő",
                "household_avg": 3,
                "denarii_year": 260,
                "wealth_denarii": "1 500 dénár",
                "wealth_desc": "Egyszerű falusi lakóház, évi kétszer egyhetes jeruzsálemi papi szolgálatból származó részesedés.",
                "scripture": "Lukács 1,5–23"
            },
            {
                "name": "Simon, a zelóta és Júdás Iskariótes családjai",
                "tier": "3–5. decilis",
                "job": "Kisebb júdeai/galileai kézműves vagy bérlő családok",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 240,
                "wealth_denarii": "900 dénár",
                "wealth_desc": "Szerény vidéki háztartás; Júdás írni-olvasni tudott és kezelte a közös erszényt, de nem volt nagybirtoka.",
                "scripture": "Lukács 6,15; János 12,4–6"
            },
            {
                "name": "Szőlőmunkás napszámosok",
                "tier": "3–5. decilis",
                "job": "Alkalmi mezőgazdasági napszámosok",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 200,
                "wealth_denarii": "200 dénár",
                "wealth_desc": "Nincs saját földjük; napi 1 dénár bér (évi ~200 munkanap), bérelt vályogház.",
                "scripture": "Máté 20,1–15"
            },
            {
                "name": "A naini özvegyasszony",
                "tier": "2. decilis",
                "job": "Özvegyasszony (fia halála előtt napszámos háztartás)",
                "household_size": "2 fő → 1 fő",
                "household_avg": 2,
                "denarii_year": 160,
                "wealth_denarii": "350 dénár",
                "wealth_desc": "Csak egy kis lakóház és alapvető használati tárgyak; egyetlen fia keresetéből éltek.",
                "scripture": "Lukács 7,11–15"
            },
            {
                "name": "A templomi szegény özvegy",
                "tier": "1. decilis",
                "job": "Nincstelen, egyedülálló özvegy (Jeruzsálem)",
                "household_size": "1 fő",
                "household_avg": 1,
                "denarii_year": 30,
                "wealth_denarii": "0,03 dénár (2 lepta)",
                "wealth_desc": "Semmilyen vagyona nem volt; a két fillér (1/32 dénár) az aznapi teljes megélhetése volt, alamizsnából élt.",
                "scripture": "Márk 12,41–44; Lukács 21,1–4"
            },
            {
                "name": "Bartimeus (és a betesdai beteg)",
                "tier": "1. decilis",
                "job": "Munkaképtelen koldusok (Jerikó / Jeruzsálem)",
                "household_size": "1 fő",
                "household_avg": 1,
                "denarii_year": 65,
                "wealth_denarii": "5 dénár",
                "wealth_desc": "Nulla vagyon: egyetlen felsőruha (Márk 10,50) és koldustál; zsinagógai alamizsnából éltek.",
                "scripture": "Márk 10,46–52; János 5,5"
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
    max_value=500000,
    value=era["ppp_rate"],
    step=1000
)


st.sidebar.markdown("---")
st.sidebar.subheader("🧮 Hova tartozna egy mai jövedelem?")
test_monthly_huf = st.sidebar.slider("Tesztelt havi nettó bevétel (Ft):", 40000, 5000000, 400000, 20000)
test_annual_denarii = (test_monthly_huf * 12) / ppp_rate
st.sidebar.info(f"Ez évi **{fmt_num(test_annual_denarii)} {era['currency']}** vásárlóerejének felel meg.")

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
        f"Éves nettó ({era['currency']})": f"{fmt_num(t['denarii_min'])} – {fmt_num(t['denarii_max'])}",
        "Mai PPP éves": f"{fmt_huf_short(huf_annual_min)} – {fmt_huf_short(huf_annual_max)}",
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
col1.metric("Becsült össznépesség", f"{fmt_num(era['total_population'])} fő")
col2.metric("Létminimum (5-6 fős család)", f"{era['subsistence_annual']} {era['currency']}/év", f"~{fmt_num(subsistence_huf_monthly)} Ft/hó PPP")
col3.metric("Létminimum alatt / határán élők", "80%", "Alsó 8 decilis")

# --- FÜLEK (TABS) ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📐 Vagyoni olló (Lorenz & Treemap)",
    "🔺 Társadalmi piramis",
    "🗺️ Földrajzi eloszlás (Térkép)",
    "🔍 Rétegek részletes elemzése",
    "📜 Bibliai szereplők"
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
    c1.metric("Népességarány", f"{tier_row['Népesség (%)']}%", f"~{fmt_num(tier_row['Becsült létszám (fő)'])} fő")
    c2.metric("Teljes háztartás mérete", tier_row["Háztartás mérete"])
    c3.metric(f"Éves háztartási nettó ({era['currency']})", tier_row[f"Éves nettó ({era['currency']})"])
    c4.metric(
        "Mai PPP havi háztartási átlag",
        fmt_huf_short(tier_row['Mai PPP havi átlag (Ft)']) + "/hó",
        f"{fmt_num(tier_row['Mai PPP havi átlag (Ft)'])} Ft/hó"
    )

    st.markdown("#### 🏠 A háztartás belső szerkezete (Oikosz / Familia)")
    hc1, hc2, hc3 = st.columns(3)
    hc1.metric("1. Családfő (pater familias)", tier_row["Családfő"])
    hc2.metric("2. Szűk családtagok", tier_row["Szűk családtagok"])
    hc3.metric("3. Házi szolgák / rabszolgák", tier_row["Házi szolgák / rabszolgák"])
    st.caption(f"💰 **Jövedelemelosztás a házon belül:** {tier_row['Házon belüli eloszlás']}")

    st.info(f"**Tipikus foglalkozások / státusz:** {tier_row['Tipikus szereplők']}")
    st.warning(f"**Vagyoni helyzet:** {tier_row['Vagyoni helyzet']}")
    st.success(f"**Megélhetési színvonal mai szemmel:** {tier_row['Életszínvonal']}")

    df_display = df.copy()
    df_display["Mai PPP havi átlag"] = df_display["Mai PPP havi átlag (Ft)"].apply(
        lambda x: f"{fmt_num(x)} Ft ({fmt_huf_short(x)})"
    )

    st.dataframe(
        df_display[["Társadalmi sáv", "Népesség (%)", "Háztartás mérete", "Családfő", "Szűk családtagok", "Házi szolgák / rabszolgák", f"Éves nettó ({era['currency']})", "Mai PPP éves", "Mai PPP havi átlag"]],
        use_container_width=True, hide_index=True
    )

with tab5:
    st.subheader("📜 Újszövetségi szereplők társadalmi és vagyoni besorolása")
    st.markdown("Az evangéliumok és az Apostolok Cselekedetei gazdasági utalásai alapján becsült nettó jövedelmi, háztartási és vagyoni adatok.")

    char_df = pd.DataFrame(era["characters"])
    char_df["Mai PPP éves jövedelem (Ft)"] = char_df["denarii_year"] * ppp_rate
    char_df["Mai PPP havi jövedelem (Ft)"] = (char_df["Mai PPP éves jövedelem (Ft)"] / 12).astype(int)
    char_df["1 főre jutó havi PPP (Ft)"] = (char_df["Mai PPP havi jövedelem (Ft)"] / char_df["household_avg"]).astype(int)

    tier_filter = st.multiselect(
        "Szűrés társadalmi sávra (hagyd üresen az összeshez):",
        options=char_df["tier"].unique().tolist(),
        default=[]
    )
    filtered_chars = char_df[char_df["tier"].isin(tier_filter)] if tier_filter else char_df

    selected_char = st.selectbox("Válassz ki egy személyt/családot a részletes adatokhoz:", filtered_chars["name"])
    c_row = filtered_chars[filtered_chars["name"] == selected_char].iloc[0]

    cc1, cc2, cc3, cc4, cc5 = st.columns(5)
    cc1.metric("Társadalmi sáv", c_row["tier"])
    cc2.metric("Háztartás mérete", c_row["household_size"])
    cc3.metric("Éves nettó", f"{fmt_num(c_row['denarii_year'])} {era['currency']}")
    cc4.metric(
        "Háztartás havi PPP",
        fmt_huf_short(c_row['Mai PPP havi jövedelem (Ft)']) + "/hó",
        f"{fmt_num(c_row['Mai PPP havi jövedelem (Ft)'])} Ft"
    )
    cc5.metric(
        "1 főre jutó havi PPP",
        fmt_huf_short(c_row['1 főre jutó havi PPP (Ft)']) + "/fő",
        f"~{fmt_num(c_row['1 főre jutó havi PPP (Ft)'])} Ft/fő"
    )

    st.info(f"**Szakma / státusz:** {c_row['job']} | **Saccolt nettó vagyon:** {c_row['wealth_denarii']} *(Bibliai hely: {c_row['scripture']})*")
    st.warning(f"**Vagyoni összetétel:** {c_row['wealth_desc']}")

    st.markdown("#### Összesített táblázat")
    char_display = filtered_chars.copy()
    char_display["Éves dénár"] = char_display["denarii_year"].apply(fmt_num)
    char_display["Havi PPP (össz)"] = char_display["Mai PPP havi jövedelem (Ft)"].apply(fmt_huf_short)
    char_display["Havi PPP / fő"] = char_display["1 főre jutó havi PPP (Ft)"].apply(fmt_huf_short)

    display_char_cols = [
        "name", "tier", "household_size", "job",
        "Éves dénár", "Havi PPP (össz)", "Havi PPP / fő", "wealth_denarii"
    ]
    st.dataframe(
        char_display[display_char_cols],
        column_config={
            "name": st.column_config.TextColumn("Szereplő / Család", width="medium"),
            "tier": st.column_config.TextColumn("Sáv", width="small"),
            "household_size": st.column_config.TextColumn("Létszám", width="small", help="A háztartás becsült összlétszáma (szűk család + szolgák)"),
            "job": st.column_config.TextColumn("Szakma / Státusz", width="medium"),
            "Éves dénár": st.column_config.TextColumn(f"Éves\n({era['currency']})", width="small", help="Adózott éves nettó háztartási bevétel"),
            "Havi PPP (össz)": st.column_config.TextColumn("Havi PPP\n(összes)", width="small", help="Teljes háztartás havi nettó bevétele mai magyar vásárlóerőn"),
            "Havi PPP / fő": st.column_config.TextColumn("Havi PPP\n/ fő", width="small", help="1 háztartástagra jutó átlagos havi összeg"),
            "wealth_denarii": st.column_config.TextColumn("Saccolt\nvagyon", width="small", help="Ingatlan, birtok, hajó, szerszám és készpénz becsült összértéke")
        },
        use_container_width=True,
        hide_index=True
    )
