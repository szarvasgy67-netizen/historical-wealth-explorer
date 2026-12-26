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
            "Ókori Egyiptom (Kr. e. 1000 körül – A XXI. dinasztia és Ámon főpapjainak kora)": {
        "description": "A Harmadik Átmeneti Kor eleje (XXI. dinasztia, I. Pszuszennész és Mencheperré főpap kora): a birodalom kettészakadása utáni templomgazdaság, ahol Alsó-Egyiptomot a taniszi fáraók, Felső-Egyiptomot pedig a thébai Ámon-papság uralta.",
        "currency": "réz deben",
        "ppp_rate": 35000,
        "subsistence_annual": 95,
        "total_population": 3000000,
        "map_center": {"lat": 27.50, "lon": 31.20},
        "map_zoom": 5.3,
        "locations": [
            {
                "name": "Tanisz (Dzsanet – Alsó-Egyiptom)",
                "lat": 30.9769,
                "lon": 31.8800,
                "tier": "Top 1% (Fáraói udvar & Északi elit)",
                "size": 35,
                "desc": "A XXI. dinasztia új fővárosa a Nílus-deltában. A királyi palota és a nevezetes ezüstkoporsós királysírok helyszíne, ahová a delta kereskedelmi és mezőgazdasági adói befolytak."
            },
            {
                "name": "Théba / Karnak (Uaszet – Felső-Egyiptom)",
                "lat": 25.7188,
                "lon": 32.6573,
                "tier": "Top 1% (Ámon-papság & Templomgazdaság)",
                "size": 34,
                "desc": "Ámon-Ré főpapjainak székhelye, akik királyi címekkel és saját hadsereggel irányították Felső-Egyiptomot. A karnaki templomkomplexum az ország legnagyobb földbirtokosa volt."
            },
            {
                "name": "Memphisz (Men-nofer)",
                "lat": 29.8447,
                "lon": 31.2508,
                "tier": "Top 2–10% (Hivatalnokok, Ptah-papság & Kézművesek)",
                "size": 25,
                "desc": "Az ősi közigazgatási központ és Ptah isten papságának székhelye; fontos ipari, hajóépítő és adóbehajtó csomópont a Nílus két országrészének határán."
            },
            {
                "name": "El-Hiba (Teudjoi – Határerőd)",
                "lat": 28.7867,
                "lon": 30.9297,
                "tier": "Top 2–10% & 6–9. decilis (Helyőrség & Tartományi irányítás)",
                "size": 20,
                "desc": "A thébai főpapok által épített kulcsfontosságú erődítmény Közép-Egyiptomban, amely a Felső- és Alsó-Egyiptom közötti határt és a nílusi hajóforgalmat ellenőrizte."
            },
            {
                "name": "Deir el-Medina / Nyugat-Théba",
                "lat": 25.7283,
                "lon": 32.6014,
                "tier": "6–9. decilis (Kézművesek & Temetői dolgozók)",
                "size": 18,
                "desc": "A királysírok egykori mesterembereinek települése; a korszakban a királyi múmiák titkos rejtekhelyekre (DB320) való átszállításának és a temetői munkáknak a bázisa."
            }
        ],
        "characters": [
            {
                "name": "I. Pszuszennész fáraó (Tanisz)",
                "tier": "Top 1%",
                "job": "Alsó- és Felső-Egyiptom királya (XXI. dinasztia)",
                "household_size": "400–800+ fő",
                "household_avg": 600,
                "denarii_year": 500000,
                "wealth_denarii": "6 000 000+ réz deben",
                "wealth_desc": "A Nílus-delta királyi birtokai, a levantei és mediterrán tengeri kereskedelem vámjai, hatalmas arany- és színezüst készletek (híres tömör ezüst koporsója is erről tanúskodik).",
                "scripture": "Taniszi királysírok leletei; Wenamon utazása (papirusz)"
            },
            {
                "name": "Mencheperré (Ámon főpapja Thébában)",
                "tier": "Top 1%",
                "job": "Ámon-Ré főpapja és Felső-Egyiptom tényleges ura",
                "household_size": "300–600+ fő",
                "household_avg": 450,
                "denarii_year": 420000,
                "wealth_denarii": "5 000 000+ réz deben",
                "wealth_desc": "A karnaki Ámon-templom óriási földbirtokai (Egyiptom szántóföldjeinek mintegy 20–30%-a), aranybányák bevételei, saját zsoldossereg és folyami flotta.",
                "scripture": "Karnaki sztélék; a száműzöttek amnesztiájának felirata"
            },
            {
                "name": "Neszipaherenmut (Ámon negyedik prófétája / Főhivatalnok)",
                "tier": "Top 1%",
                "job": "Főpapi helyettes és templomi vagyonkezelő",
                "household_size": "50–100 fő",
                "household_avg": 75,
                "denarii_year": 55000,
                "wealth_denarii": "450 000 réz deben",
                "wealth_desc": "Thébai palotaszerű városi villa, örökletes papi javadalmak, gabonaraktárak és több tucat házi szolga.",
                "scripture": "Thébai papi temetkezések és papirusz-nyilvántartások"
            },
            {
                "name": "Wenamon (Ámon templomának megbízottja)",
                "tier": "Top 2–10%",
                "job": "Templomi főhivatalnok és kereskedelmi követ",
                "household_size": "15–25 fő",
                "household_avg": 20,
                "denarii_year": 4800,
                "wealth_denarii": "38 000 réz deben",
                "wealth_desc": "Magas rangú írnoki és papi státusz, saját kíséret, arany- és ezüstkészlet (Bübloszba cédrusfáért indulva több deben aranyat és ezüstöt vitt magával).",
                "scripture": "Wenamon jelentése (Moszkvai 120. papirusz)"
            },
            {
                "name": "Piankh / Líbiai származású helyőrségparancsnok (El-Hiba)",
                "tier": "Top 2–10%",
                "job": "Katonai parancsnok és földbirtokos",
                "household_size": "25–50 fő",
                "household_avg": 35,
                "denarii_year": 7500,
                "wealth_denarii": "65 000 réz deben",
                "wealth_desc": "A katonai szolgálatért adományozott adómentes földbirtokok (kleruchia előzményei), fegyverzet, harci szekér és rabszolgák.",
                "scripture": "El-Hibai archívum és kései ramesszida levelek"
            },
            {
                "name": "Butehamon (A királyi nekropolisz írnoka)",
                "tier": "6–9. decilis",
                "job": "Királyi írnok és a múmiák újratemetésének felügyelője",
                "household_size": "8–14 fő",
                "household_avg": 11,
                "denarii_year": 480,
                "wealth_denarii": "3 200 réz deben",
                "wealth_desc": "Medinet Habu-i kő- és vályogház, írnoki gabonajárandóság, kisebb bérbe adott szántóparcellák és díszes fakoporsó.",
                "scripture": "Kései ramesszida levelek (LRL); DB320 múmiacímkék"
            },
            {
                "name": "Képzett kőfaragó / festőmester (Nyugat-Théba)",
                "tier": "6–9. decilis",
                "job": "Templomi és temetői kézműves mester",
                "household_size": "6–9 fő",
                "household_avg": 7,
                "denarii_year": 220,
                "wealth_denarii": "1 100 réz deben",
                "wealth_desc": "Állami/templomi gabonafejadag (havi kb. 5,5 zsák árpa és búza), saját szerszámok, mellékkereset magánsírok és koporsók díszítéséből.",
                "scripture": "Deir el-Medina-i osztrakonok és bérlisták"
            },
            {
                "name": "Nílusi fellah (templomi vagy királyi földműves)",
                "tier": "3–5. decilis",
                "job": "Öntözéses földműves bérlő (ihuti)",
                "household_size": "5–7 fő",
                "household_avg": 6,
                "denarii_year": 110,
                "wealth_denarii": "280 réz deben",
                "wealth_desc": "Nincs saját földtulajdona: a templom vagy a fáraó földjét műveli, a termés 50–70%-át adóként beszolgáltatja, a maradékból tartja el családját.",
                "scripture": "Wilbour-papirusz (földmérési és adóügyi nyilvántartás)"
            },
            {
                "name": "Napszámos csatornaásó / téglavető",
                "tier": "2. decilis",
                "job": "Idénymunkás és közmunkára kötelezett szegény",
                "household_size": "3–5 fő",
                "household_avg": 4,
                "denarii_year": 60,
                "wealth_denarii": "50 réz deben",
                "wealth_desc": "Egyszobás vályogkunyhó, néhány cserépedény; az áradás idején kényszermunkán (gátépítés) dolgozik napi kenyér- és sörfejadagért.",
                "scripture": "Anasztázi-papiruszok (szatirikus leírások a munkások életéről)"
            },
            {
                "name": "Templomi hadifogoly szolga / koldus (Théba)",
                "tier": "1. decilis",
                "job": "Rabszolga vagy munkaképtelen szegény",
                "household_size": "1–2 fő",
                "household_avg": 2,
                "denarii_year": 25,
                "wealth_denarii": "0 réz deben",
                "wealth_desc": "Saját vagyona nincs; a templomok raktáraiból kapott minimális gabonafejadagon vagy a kapuk előtt osztott alamizsnán él.",
                "scripture": "Nagy Harris-papirusz; bölcsességi intelmek (Amenemope)"
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Fáraói udvar, Ámon főpapjai, hadvezérek)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 42.0,
                "household_size": "50–800+ fő",
                "head_count": "1 fő (fáraó / főpap / vezír)",
                "family_count": "10–40 fő (királyi/főpapi családtagok)",
                "servants_count": "40–750+ fő (írnokok, zsoldosok, házi szolgák)",
                "intra_household_dist": "A templomi és királyi birtokok hatalmas gabona-, arany- és lenjövedelme a fáraó (Tanisz) és Ámon főpapja (Théba) raktáraiba fut össze; az udvartartás és a líbiai zsoldostisztek kiemelt ellátást kapnak.",
                "denarii_min": 35000,
                "denarii_max": 500000,
                "denarii_avg": 115000,
                "roles": "I. Pszuszennész fáraó és taniszi udvara, Mencheperré thébai főpap, vezírek, a főpapság vezetői és a líbiai zsoldossereg főparancsnokai.",
                "wealth_notes": "Monumentális kőpaloták, az ország szántóföldjeinek jelentős részét birtokló templomgazdaságok, tömör ezüst és arany temetkezési kincsek, folyami flották.",
                "living_standard": "Istenkirályi és főpapi pompa (mai PPP-n havi 100 millió – 1,5 milliárd Ft háztartási szint); a templomgazdaság révén még erősebb vagyoni koncentráció, mint a korabeli Izraelben."
            },
            {
                "tier": "Top 2–10% (Papok, főhivatalnokok, katonatisztek)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 26.0,
                "household_size": "12–60 fő",
                "head_count": "1 fő",
                "family_count": "5–12 fő",
                "servants_count": "6–45 fő (szolgák, földműves bérlők, hajósok)",
                "intra_household_dist": "A családfő papi javadalmakból, adómentes katonai birtokokból vagy magas állami tisztségből él; a háztartás tágas, kertes városi villában lakik.",
                "denarii_min": 1400,
                "denarii_max": 22000,
                "denarii_avg": 5200,
                "roles": "Középszintű papok, királyi írnokok, kerületi kormányzók (nomarkhészek), kereskedelmi követek (pl. Wenamon), líbiai katonatisztek.",
                "wealth_notes": "Bérbe adott szántóföldek, szőlőskertek, jószágállomány, díszes családi sírkamrák és múmiakoporsók.",
                "living_standard": "Kifinomult arisztokrata jólét (mai PPP-n havi 4 – 64 millió Ft); írástudásuk és hivataluk révén mentesültek a fizikai munka alól."
            },
            {
                "tier": "6–9. decilis (Kézművesek, alsóbb írnokok, jobb módú bérlők)",
                "short": "6–9. decilis",
                "share_pct": 40.0,
                "income_share_pct": 21.0,
                "household_size": "5–10 fő",
                "head_count": "1 fő",
                "family_count": "4–9 fő",
                "servants_count": "0–1 fő",
                "intra_household_dist": "A család a templomtól vagy az államtól kapott havi gabonafejadagra (árpa, búza) és a kézműves mellékkeresetekre támaszkodik; a nők lenfonással és szövéssel egészítik ki a jövedelmet.",
                "denarii_min": 135,
                "denarii_max": 600,
                "denarii_avg": 290,
                "roles": "Templomi kézművesek (kőfaragók, ácsok, ötvösök), alsóbb szintű írnokok, hajósok, saját szerszámokkal rendelkező bérlőgazdák.",
                "wealth_notes": "Többszobás vályogtéglából épült ház, réz szerszámok, egy-két szamár, néhány kecske és kisebb megtakarítás.",
                "living_standard": "Biztos megélhetés (mai PPP-n havi 390 ezer – 1,75 millió Ft családonként); a Nílus-völgy termékenysége stabil élelmiszer-ellátást adott, amíg a fejadagok időben megérkeztek."
            },
            {
                "tier": "3–5. decilis (Nílusi földművesek – fellahok)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 7.5,
                "household_size": "4–7 fő",
                "head_count": "1 fő",
                "family_count": "3–6 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Az egész család a templomi vagy királyi földeken dolgozik; a termés nagy részét az adószedők elviszik, a maradék alapvető élelemre (kenyér, sör, hagyma, hüvelyesek) elég.",
                "denarii_min": 80,
                "denarii_max": 130,
                "denarii_avg": 100,
                "roles": "Nílusi parasztok (ihuti), pásztorok, halászok, madarászok a Delta-vidéken.",
                "wealth_notes": "Egyszerű vályogtéglaház lapos tetővel, alapvető fa eke és sarló; a föld nem az övék, így vagyonuk alig volt.",
                "living_standard": "Létminimum körüli élet (mai PPP-n havi 230 – 380 ezer Ft); az adóbehajtás szigorú volt, a nem fizetőket testi fenyítéssel sújtották."
            },
            {
                "tier": "2. decilis (Napszámosok, csatornaásók, szegény özvegyek)",
                "short": "2. decilis",
                "share_pct": 10.0,
                "income_share_pct": 2.5,
                "household_size": "2–4 fő",
                "head_count": "1 fő",
                "family_count": "1–3 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Állandó földparcella nélküli munkások; az áradás hónapjaiban állami közmunkákból (gátépítés, kőszállítás) tartják fenn magukat.",
                "denarii_min": 45,
                "denarii_max": 75,
                "denarii_avg": 60,
                "roles": "Idénymunkás aratók, téglavetők, mosónők, csonka családok.",
                "wealth_notes": "Minimális ingóságok (gyékény, néhány cserépedény, egy lenvászon ágyékkötő vagy ruha).",
                "living_standard": "Folyamatos szűkölködés (mai PPP-n havi 130 – 220 ezer Ft); rossz nílusi áradás esetén azonnal éhínség fenyegette őket."
            },
            {
                "tier": "1. decilis – Alsó 10% (Templomi szolgák, betegek, koldusok)",
                "short": "1. decilis",
                "share_pct": 10.0,
                "income_share_pct": 1.0,
                "household_size": "1–2 fő",
                "head_count": "1 fő",
                "family_count": "0–1 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Kiszolgáltatott egyének vagy hadifogoly rabszolgák, akik a templomok napi élelmiszerosztásától és a vallási alamizsnától függnek.",
                "denarii_min": 18,
                "denarii_max": 40,
                "denarii_avg": 28,
                "roles": "Templomi rabszolgák, megrokkant munkások, vakok, magukra maradt idősek és árvák.",
                "wealth_notes": "Semmilyen magántulajdonuk nincs.",
                "living_standard": "Puszta túlélés (mai PPP-n havi 50 – 115 ezer Ft); az ókori egyiptomi erkölcsi intelmek (pl. Amenemope) külön hangsúlyozták a szegények és özvegyek védelmét."
            }
        ]
    },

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
    },
"Mátyás király kora (1480-as évek – Reneszánsz nagyhatalom)": {
        "description": "A központosított királyi hatalom, a Fekete Sereg és a rendkívüli hadiadók (füstpénz) korszaka. A gazdaság alapja az értékálló magyar aranyforint, a sóbányászat és a Nyugat-Európába irányuló marhakivitel volt.",
        "currency": "aranyforint",
        "ppp_rate": 90000,
        "subsistence_annual": 9,
        "total_population": 3800000,
        "map_center": {"lat": 47.4979, "lon": 19.0402},
        "map_zoom": 6.0,
        "locations": [
            {
                "name": "Buda és Visegrád (Királyi központ)",
                "lat": 47.4960,
                "lon": 19.0390,
                "tier": "Top 1% (Királyi udvar & Bárók)",
                "size": 32,
                "desc": "A reneszánsz királyi palota, a Corvina-könyvtár és a leggazdagabb főpapok, bárók, valamint távolsági kereskedők székhelye."
            },
            {
                "name": "Körmöcbánya és Selmecbánya (Bányavárosok)",
                "lat": 48.7050,
                "lon": 18.9180,
                "tier": "Top 2–10% (Bányapolgárság)",
                "size": 24,
                "desc": "Európa legfontosabb arany- és ezüstbányái; itt verték az értékálló magyar aranyforintot, jómódú német-magyar bányapolgársággal."
            },
            {
                "name": "Debrecen és Szeged (Mezővárosok)",
                "lat": 47.5310,
                "lon": 21.6270,
                "tier": "Top 2–10% & Tőzsér parasztpolgárok",
                "size": 26,
                "desc": "A szürkemarha-kereskedelem központjai. Innen hajtották lábon a több tízezres gulyákat Bécs és Velence piacaira."
            },
            {
                "name": "Alföldi és dunántúli jobbágyfalvak",
                "lat": 46.9000,
                "lon": 19.6900,
                "tier": "3–9. decilis (Jobbágyság)",
                "size": 30,
                "desc": "A lakosság 85%-ának otthona; önellátó gabonatermelés és állattartás jellemezte, amelyet a füstpénz és a kilenced terhelt."
            }
        ],
        "characters": [
            {
                "name": "Hunyadi Mátyás király (és a királyi udvar)",
                "tier": "Top 1%",
                "job": "Magyarország és Csehország királya (Buda)",
                "household_size": "300–500 fő",
                "household_avg": 400,
                "denarii_year": 750000,
                "wealth_denarii": "3 500 000+ aranyforint",
                "wealth_desc": "Királyi várak, sókamarák, nemesfémbányák, a Fekete Sereg fenntartása (évi ~400–500 ezer aranyforint) és az itáliai reneszánsz pompa.",
                "scripture": "Thuróczy-krónika / Királyi számadáskönyvek"
            },
            {
                "name": "Szapolyai István nádor",
                "tier": "Top 1%",
                "job": "Nádorispán, szepesi örökös főispán, nagybirtokos",
                "household_size": "60–120 fő",
                "household_avg": 90,
                "denarii_year": 25000,
                "wealth_denarii": "300 000 aranyforint",
                "wealth_desc": "Több tucat vár (pl. Szepes, Trencsén), több száz jobbágyfalu, saját bandérium és hatalmas bányajövedelmek.",
                "scripture": "1480-as évek adóösszeírásai"
            },
            {
                "name": "Haller János (budai nagykereskedő)",
                "tier": "Top 2–10%",
                "job": "Távolsági posztó- és fűszerkereskedő, városi tanácsos",
                "household_size": "10–15 fő",
                "household_avg": 12,
                "denarii_year": 600,
                "wealth_denarii": "5 500 aranyforint",
                "wealth_desc": "Többszintes kőház a budai Várban, bécsi és nürnbergi kereskedelmi lerakatok, bányarészek és 4–5 házi cseléd.",
                "scripture": "Budai jogkönyv / Kereskedelmi jegyzékek"
            },
            {
                "name": "Debreceni marhatőzsér gazda",
                "tier": "Top 2–10%",
                "job": "Szarvasmarha-kereskedő mezővárosi polgár",
                "household_size": "8–10 fő",
                "household_avg": 9,
                "denarii_year": 95,
                "wealth_denarii": "650 aranyforint",
                "wealth_desc": "Tágas mezővárosi porta, bérelt puszták és 80–100 szürkemarha (egy ökör ára ~2,5–3 aranyforint volt).",
                "scripture": "Debreceni városi számadáskönyvek"
            },
            {
                "name": "Fekete Sereg nehézlovas zsoldosa",
                "tier": "6–9. decilis",
                "job": "Hivatásos királyi zsoldos katona",
                "household_size": "2–3 fő",
                "household_avg": 2.5,
                "denarii_year": 36,
                "wealth_denarii": "55 aranyforint",
                "wealth_desc": "Havi 3 aranyforint zsold lovanként, teljes lemezvért, két harci ló, fegyverzet és a hadizsákmányból származó ezüst.",
                "scripture": "Királyi zsoldlisták (1480-as évek)"
            },
            {
                "name": "Egész telkes dunántúli jobbágycsalád",
                "tier": "6–9. decilis",
                "job": "Önellátó szántóvető és szőlősgazda jobbágy",
                "household_size": "6–7 fő",
                "household_avg": 6.5,
                "denarii_year": 14,
                "wealth_denarii": "45 aranyforint",
                "wealth_desc": "Örökíthető jobbágytelek (~30 hold szántó használata), 2–4 ökör, eke, szőlőhegyi pince; a termés kilencedét és tizedét adta le.",
                "scripture": "1486. évi dekrétumok"
            },
            {
                "name": "Házatlan borsodi zsellér családja",
                "tier": "Alsó 20%",
                "job": "Napszámos, szőlőkapás, aratómunkás",
                "household_size": "4–5 fő",
                "household_avg": 4.5,
                "denarii_year": 5,
                "wealth_denarii": "4 aranyforint",
                "wealth_desc": "Nincs saját telke és igásállata; mások birtokán végzett napszámból (napi 3–4 dénár/fillér) és terményrészesedésből élt.",
                "scripture": "Dika-összeírások (füstpénz)"
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Főnemesek, főpapok, királyi udvar)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 38.0,
                "household_size": "30–120+ fő",
                "head_count": "1 fő (báró / érsek)",
                "family_count": "5–8 fő",
                "servants_count": "25–110+ fő (familiárisok, testőrök)",
                "intra_household_dist": "A családfő birtokolja a várakat és uradalmakat; a familiárisok és magánhadsereg katonái kosztot, ruhát és zsoldot kapnak.",
                "denarii_min": 2000,
                "denarii_max": 30000,
                "denarii_avg": 8000,
                "roles": "Országos méltóságok, várurak, érsekek, püspökök (Szapolyai, Újlaki, Báthori, Bakócz).",
                "wealth_notes": "Az ország termőföldjének több mint felét, váruradalmakat és bányajövedelmeket birtokoltak.",
                "living_standard": "Fejedelmi luxus (mai PPP-n havi 15–225 millió Ft); itáliai reneszánsz építkezések, külföldi fűszerek és selymek."
            },
            {
                "tier": "Top 2–10% (Középnemesség, városi patríciusok, tőzsérek)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 26.0,
                "household_size": "7–15 fő",
                "head_count": "1 fő",
                "family_count": "4–6 fő",
                "servants_count": "2–8 fő (udvarbíró, inasok, cselédek)",
                "intra_household_dist": "A nemesi kúria vagy városi polgárház közös gazdálkodása; a céhmestereknél legények és inasok, a nemeseknél cselédek élnek.",
                "denarii_min": 60,
                "denarii_max": 1500,
                "denarii_avg": 250,
                "roles": "Birtokos megyei nemesek, szabad királyi városok polgárai, céhmesterek, gazdag marhakereskedők.",
                "wealth_notes": "Kisebb nemesi birtokok, városi kőházak, céhes műhelyek, kereskedelmi tőke és gulyák.",
                "living_standard": "Kényelmes, biztos megélhetés (mai PPP-n havi 450 ezer – 11 millió Ft); hús- és borfogyasztás, adómentesség vagy városi kiváltságok."
            },
            {
                "tier": "6–9. decilis (Egész telkes jobbágyok, bocskoros nemesek)",
                "short": "6–9. decilis",
                "share_pct": 40.0,
                "income_share_pct": 23.0,
                "household_size": "5–7 fő",
                "head_count": "1 fő",
                "family_count": "4–6 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nagycsaládi munkamegosztás; a pénzforgalom kicsi, a megélhetés alapja a saját termény és az állatállomány.",
                "denarii_min": 11,
                "denarii_max": 45,
                "denarii_avg": 18,
                "roles": "Egész és féltelkes jobbágyok, egy telken gazdálkodó 'bocskoros' nemesek, falusi kovácsok, molnárok.",
                "wealth_notes": "Örökös jobbágytelek használati joga, 2–4 igásállat (ökör, ló), ekék és szerszámok.",
                "living_standard": "Szerény, önellátó paraszti élet (mai PPP-n havi 82–337 ezer Ft); jó termés esetén tartalékoltak, de a rendkívüli füstpénz terhelte őket."
            },
            {
                "tier": "3–5. decilis (Negyedtelkes jobbágyok, házas zsellérek)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 9.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Minden családtag dolgozik; a felesleg nagy részét elviszi a kilenced, a tized és az évi 1 aranyforintos füstpénz.",
                "denarii_min": 7,
                "denarii_max": 10,
                "denarii_avg": 8.5,
                "roles": "Kisparcellás jobbágyok, házas zsellérek, bányamunkások, várkatonák.",
                "wealth_notes": "Csak egy kis vályog- vagy boronaház és apró kert; nincs saját igásfogatuk.",
                "living_standard": "Létminimum határa (mai PPP-n havi 52–75 ezer Ft); egy rossz aratás vagy aszály azonnal adósságba sodorta őket."
            },
            {
                "tier": "1–2. decilis (Házatlan zsellérek, cselédek, koldusok)",
                "short": "Alsó 20%",
                "share_pct": 20.0,
                "income_share_pct": 4.0,
                "household_size": "1–4 fő",
                "head_count": "1 fő",
                "family_count": "0–3 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nincs saját gazdasági tőke; napi bérért vagy koszt-kvártélyért szolgálnak mások portáján.",
                "denarii_min": 2,
                "denarii_max": 6,
                "denarii_avg": 4,
                "roles": "Házatlan zsellérek, uradalmi béresek, pásztorbojtárok, városi ispotályok szegényei.",
                "wealth_notes": "Gyakorlatilag nulla vagyon (ruházat és néhány kéziszerszám).",
                "living_standard": "Mélyszegénység (mai PPP-n havi 15–45 ezer Ft); egyhangú táplálkozás (kása, kenyér, káposzta) és téli éhezésveszély."
            }
        ]
    },
    "18. századi Magyarország (1780-as évek – II. József kora)": {
        "description": "A török kiűzése utáni nagy népességrobbanás, a betelepítések és a felvilágosult abszolutizmus kora. A társadalmat Mária Terézia 1767-es úrbéri rendelete és az Európában egyedülállóan népes magyar nemesség határozza meg.",
        "currency": "rajnai forint",
        "ppp_rate": 13500,
        "subsistence_annual": 50,
        "total_population": 9500000,
        "map_center": {"lat": 47.1625, "lon": 19.5033},
        "map_zoom": 6.0,
        "locations": [
            {
                "name": "Pozsony és Buda-Pest (Kormányzati központok)",
                "lat": 48.1480,
                "lon": 17.1070,
                "tier": "Top 1–10% (Arisztokrácia & Polgárság)",
                "size": 30,
                "desc": "Országgyűlések, a királyi helytartótanács, arisztokrata paloták, egyetem (1777-től Budán) és polgárosodó kereskedővárosok."
            },
            {
                "name": "Eszterháza / Fertőd (Főúri rezidencia)",
                "lat": 47.6200,
                "lon": 16.8710,
                "tier": "Top 1% (Mágnások)",
                "size": 26,
                "desc": "A 'magyar Versailles', ahol Esterházy 'Fényes' Miklós herceg udvartartása és Joseph Haydn zenekara működött."
            },
            {
                "name": "Bácska és Bánság (Betelepített mintafalvak)",
                "lat": 45.7500,
                "lon": 20.5000,
                "tier": "6–9. decilis (Módosabb jobbágyság)",
                "size": 28,
                "desc": "Mária Terézia által betelepített sváb, magyar és szerb gazdák virágzó gabonatermelő vidéke."
            },
            {
                "name": "Észak-magyarországi és dunántúli uradalmak",
                "lat": 48.1000,
                "lon": 20.3000,
                "tier": "1–5. decilis (Aprótelkesek & Zsellérek)",
                "size": 30,
                "desc": "Sűrűn lakott jobbágyfalvak, ahol a gyors népességnövekedés miatt elaprózódtak a telkek és nőtt a zsellérek aránya."
            }
        ],
        "characters": [
            {
                "name": "Esterházy 'Fényes' Miklós herceg",
                "tier": "Top 1%",
                "job": "Birodalmi herceg, tábornagy, nagybirtokos főúr",
                "household_size": "150–300+ fő",
                "household_avg": 220,
                "denarii_year": 450000,
                "wealth_denarii": "12 000 000+ rajnai forint",
                "wealth_desc": "Több mint 1 millió hold birtok, 29 uradalom, eszterházai és kismartoni kastélyok, saját operaház és zenekar.",
                "scripture": "Esterházy hercegi levéltár (1780-as évek)"
            },
            {
                "name": "Birtokos megyei középnemes ('Bene possessionatus')",
                "tier": "Top 2–10%",
                "job": "Vármegyei alispán, 800 holdas földbirtokos",
                "household_size": "12–16 fő",
                "household_avg": 14,
                "denarii_year": 3200,
                "wealth_denarii": "45 000 rajnai forint",
                "wealth_desc": "Klasszicista kúria, 500–800 hold majorsági föld, szőlőbirtok, 40 jobbágycsalád robotja és kilencede.",
                "scripture": "1784–87-es első népszámlálás"
            },
            {
                "name": "Pesti céhes mesterember / kereskedő",
                "tier": "Top 2–10%",
                "job": "Polgárjogú posztókereskedő vagy nyomdász (Pest)",
                "household_size": "7–9 fő",
                "household_avg": 8,
                "denarii_year": 750,
                "wealth_denarii": "6 500 rajnai forint",
                "wealth_desc": "Belvárosi polgárház, üzlethelyiség vagy műhely, 2–3 segéd és inas, biztos városi megrendelések.",
                "scripture": "Pesti városi adóösszeírások"
            },
            {
                "name": "Bessenyei György (író, testőr, kisbirtokos)",
                "tier": "6–9. decilis",
                "job": "Magyar nemesi testőr, később birtokán élő író",
                "household_size": "3–4 fő",
                "household_avg": 3.5,
                "denarii_year": 280,
                "wealth_denarii": "3 200 rajnai forint",
                "wealth_desc": "Szerény bihari (pusztakovácsi) nemesi birtok, könyvtár és irodalmi munkásság.",
                "scripture": "Bessenyei levelezése / Életrajzi adatok"
            },
            {
                "name": "Egész telkes úrbéres jobbágy",
                "tier": "6–9. decilis",
                "job": "Szántóvető jobbágy (Mária Terézia úrbére alatt)",
                "household_size": "6–7 fő",
                "household_avg": 6.5,
                "denarii_year": 115,
                "wealth_denarii": "450 rajnai forint",
                "wealth_desc": "1 belső telek, ~24–30 hold szántó, 4 igásállat; évi 52 nap igás vagy 104 nap gyalogrobot terhelte.",
                "scripture": "1767. évi Úrbéri Tabellák"
            },
            {
                "name": "Házatlan zsellér / Vándor napszámos",
                "tier": "Alsó 20%",
                "job": "Mezőgazdasági idénymunkás, uradalmi béres",
                "household_size": "4–5 fő",
                "household_avg": 4.5,
                "denarii_year": 32,
                "wealth_denarii": "25 rajnai forint",
                "wealth_desc": "Nincs saját háza, más jobbágy portáján lakik ('lakó zsellér'); napi 12–15 krajcár bérért dolgozik.",
                "scripture": "II. József-kori összeírások"
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Arisztokrácia, főpapság, nagybirtokosok)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 36.0,
                "household_size": "40–200+ fő",
                "head_count": "1 fő (herceg / gróf / főpap)",
                "family_count": "5–8 fő",
                "servants_count": "35–190+ fő (udvartartás, zenekar, tisztek)",
                "intra_household_dist": "Hatalmas hitbizományi vagyonok; udvartartás, zenészek, titkárok és cselédek százai éltek a kastélyokban.",
                "denarii_min": 10000,
                "denarii_max": 450000,
                "denarii_avg": 45000,
                "roles": "Hercegek, grófok, bárók, püspökök (Esterházy, Festetics, Batthyány, Grassalkovich).",
                "wealth_notes": "Barokk kastélyok, több tízezer holdas birtokok; a megművelt földek több mint fele az ő kezükben volt.",
                "living_standard": "Bécsi és párizsi szintű főúri luxus (mai PPP-n havi 11–500 millió Ft), teljes adómentesség."
            },
            {
                "tier": "Top 2–10% (Középnemesség, városi polgárság, értelmiség)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 25.0,
                "household_size": "6–14 fő",
                "head_count": "1 fő",
                "family_count": "4–6 fő",
                "servants_count": "1–7 fő (gazdatiszt, komorna, cselédek)",
                "intra_household_dist": "A nemesi kúria vagy polgári műhely bevételeiből él a család, a cselédség és a fiúk taníttatása.",
                "denarii_min": 350,
                "denarii_max": 8000,
                "denarii_avg": 1100,
                "roles": "Megyei középnemesek, szabad királyi városok polgárai, ügyvédek, orvosok, mérnökök.",
                "wealth_notes": "Klasszicista kúriák, városi polgárházak, szőlőbirtokok, kereskedelmi tőke és könyvtár.",
                "living_standard": "Jómódú polgári / nemesi életvitel (mai PPP-n havi 390 ezer – 9 millió Ft); kultúra, utazás, biztos megélhetés."
            },
            {
                "tier": "6–9. decilis (Egész/fél telkes jobbágyok, kisnemesek, iparosok)",
                "short": "6–9. decilis",
                "share_pct": 40.0,
                "income_share_pct": 25.0,
                "household_size": "5–7 fő",
                "head_count": "1 fő",
                "family_count": "4–6 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "A gazdaság önellátó; a felesleges gabonát és bort a helyi vásárokon értékesítik az adók kifizetésére.",
                "denarii_min": 80,
                "denarii_max": 300,
                "denarii_avg": 135,
                "roles": "Egész és féltelkes jobbágyok, adómentes 'hétszilvafás' kisnemesek, vidéki kézművesek, falusi tanítók.",
                "wealth_notes": "Államilag védett úrbéres telek (16–40 hold), igásmarhák, szerszámok, saját vályog- vagy téglaház.",
                "living_standard": "Stabil paraszti lét (mai PPP-n havi 90–337 ezer Ft), de erős állami (porció) és földesúri (robot, kilenced) terhekkel."
            },
            {
                "tier": "3–5. decilis (Töredéktelkes jobbágyok, bányászok)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 10.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "A kis földterület már nem tartja el a családot, kiegészítő napszámra vagy fuvarozásra szorulnak.",
                "denarii_min": 45,
                "denarii_max": 75,
                "denarii_avg": 58,
                "roles": "Negyedtelkes jobbágyok, házas zsellérek, bányavidéki munkások, uradalmi cselédek.",
                "wealth_notes": "Kicsi ház és konyhakert, 1-2 sertés vagy tehén, tartalékok hiánya.",
                "living_standard": "Létminimum határa (mai PPP-n havi 50–84 ezer Ft); szűkös étrend (kenyér, kása, burgonya, kukorica)."
            },
            {
                "tier": "1–2. decilis (Házatlan zsellérek, cselédek, szegények)",
                "short": "Alsó 20%",
                "share_pct": 20.0,
                "income_share_pct": 4.0,
                "household_size": "1–4 fő",
                "head_count": "1 fő",
                "family_count": "0–3 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Nincs saját gazdaság; napi 10–15 krajcáros idénymunkából vagy községi alamizsnából tartják fenn magukat.",
                "denarii_min": 18,
                "denarii_max": 42,
                "denarii_avg": 28,
                "roles": "Házatlan zsellérek, kubikosok, vándormunkások, magányos öregek, rokkant katonák.",
                "wealth_notes": "Teljes vagyontalanság; albérletben vagy cselédlakásban éltek.",
                "living_standard": "Létminimum alatti szegénység (mai PPP-n havi 20–47 ezer Ft); betegség vagy rossz termés esetén nyomor."
            }
        ]
    },
    "18. századi Hajdúszoboszló (Szabad hajdúváros)": {
        "description": "Különleges társadalmi sziget a 18. századi Magyarországon: itt nem voltak földesurak és jobbágyok. A lakosság kollektív nemesi szabadsággal (Hajdúkerület autonómiája) rendelkezik, a gazdaság alapja pedig a hatalmas legelőkön folytatott extenzív szürkemarha- és juhtenyésztés.",
        "currency": "rajnai forint",
        "ppp_rate": 13500,
        "subsistence_annual": 48,
        "total_population": 7800,
        "map_center": {"lat": 47.4485, "lon": 21.3886},
        "map_zoom": 11.5,
        "locations": [
            {
                "name": "Belsőváros és a Városháza környéke",
                "lat": 47.4485,
                "lon": 21.3915,
                "tier": "Top 5% (Városi elit)",
                "size": 28,
                "desc": "A városi tanács, a megerősített református templom, a főhadnagy és a leggazdagabb tőzsércsaládok módos portái."
            },
            {
                "name": "Hajdú-telkek övezete (Belső lakóövezet)",
                "lat": 47.4530,
                "lon": 21.3820,
                "tier": "6–9. decilis (Birtokos hajdúk)",
                "size": 30,
                "desc": "A teljes jogú szabad hajdúpolgárok tágas udvarházai, istállói és gabonás vermei, ahonnan a külső szántókra jártak dolgozni."
            },
            {
                "name": "Kézműves és zsellér utcák (Külváros)",
                "lat": 47.4410,
                "lon": 21.3980,
                "tier": "3–5. decilis (Kisgazdák, iparosok)",
                "size": 24,
                "desc": "A városba beköltözött kézművesek (csizmadiák, szűcsök, kovácsok) műhelyei és a telek nélküli lakók ('lakók') szerényebb házai."
            },
            {
                "name": "Szoboszlói puszták és legelők (Angyalháza)",
                "lat": 47.4750,
                "lon": 21.3150,
                "tier": "1–5. decilis (Pásztorok & Bojtárok)",
                "size": 26,
                "desc": "A város hatalmas külső legelői, ahol a számadó gulyások, juhászok és bojtárok egész évben kint őrizték a több ezres nyájakat."
            }
        ],
        "characters": [
            {
                "name": "Hajdúszoboszló város főhadnagya",
                "tier": "Top 5% (Városi elit)",
                "job": "Választott városvezető, nagyállattartó gazda",
                "household_size": "10–14 fő",
                "household_avg": 12,
                "denarii_year": 2400,
                "wealth_denarii": "28 000 rajnai forint",
                "wealth_desc": "Több száz holdnyi bérelt pusztai legelő, 150–200 darabos szürkemarha-gulya, kőház a főtéren és 5 cseléd.",
                "scripture": "Hajdúszoboszlói Városi Tanács jegyzőkönyvei"
            },
            {
                "name": "Jómódú szoboszlói tőzsér gazda",
                "tier": "Top 5% (Városi elit)",
                "job": "Marha- és gabonakereskedő szabad hajdúpolgár",
                "household_size": "8–11 fő",
                "household_avg": 9.5,
                "denarii_year": 1400,
                "wealth_denarii": "16 000 rajnai forint",
                "wealth_desc": "Kiterjedt legelőbérletek, ménes és gulya, a bécsi és pesti marhavásárok rendszeres szereplője.",
                "scripture": "Hajdúkerületi adó- és vagyonösszeírások"
            },
            {
                "name": "Birtokos hajdúgazda ('Telkes hajdú')",
                "tier": "6–9. decilis (Birtokos hajdúk)",
                "job": "Szabad gazdálkodó polgár",
                "household_size": "6–7 fő",
                "household_avg": 6.5,
                "denarii_year": 240,
                "wealth_denarii": "2 200 rajnai forint",
                "wealth_desc": "Saját hajdútelek, 30–50 hold szántó- és közös legelőhasználat, 15–25 jószág; teljesen mentes a földesúri robottól.",
                "scripture": "1780-as évekbeli szoboszlói telekkönyvek"
            },
            {
                "name": "Szoboszlói csizmadia / szűcsmester",
                "tier": "3–5. decilis (Kisgazdák, iparosok)",
                "job": "Céhes kézműves mester (iparos polgár)",
                "household_size": "5–6 fő",
                "household_avg": 5.5,
                "denarii_year": 110,
                "wealth_denarii": "650 rajnai forint",
                "wealth_desc": "Kisebb lakóház és műhely, bőrkészletek, szerszámok, 1–2 tehén a közös városi csordában.",
                "scripture": "Hajdúszoboszlói céhiratok"
            },
            {
                "name": "Pusztai számadó gulyás / juhász",
                "tier": "3–5. decilis (Kisgazdák, iparosok)",
                "job": "A város vagy egy gazdag tőzsér alkalmazott főpásztora",
                "household_size": "4–5 fő",
                "household_avg": 4.5,
                "denarii_year": 85,
                "wealth_denarii": "320 rajnai forint",
                "wealth_desc": "Konvenciós fizetés (gabona, szalonna, só, készpénz) + 10–15 saját tulajdonú állat tartása a közös nyájban.",
                "scripture": "Pásztorszerződések (konvenciók)"
            },
            {
                "name": "Házatlan lakó / Bojtár ('Zsellér')",
                "tier": "Alsó 25%",
                "job": "Pásztorbojtár, béres, napszámos",
                "household_size": "3–4 fő",
                "household_avg": 3.5,
                "denarii_year": 38,
                "wealth_denarii": "30 rajnai forint",
                "wealth_desc": "Nincs teljes jogú hajdúbirtoka; más gazdák házánál lakik ('lakó') vagy a pusztán szolgál évi bérért.",
                "scripture": "Városi 'lakó'-összeírások"
            }
        ],
        "tiers": [
            {
                "tier": "Top 5% (Városi elit, gazdag tőzsérek, elöljárók)",
                "short": "Top 5%",
                "share_pct": 5.0,
                "income_share_pct": 24.0,
                "household_size": "8–14 fő",
                "head_count": "1 fő (főhadnagy / tőzsér)",
                "family_count": "4–6 fő",
                "servants_count": "3–7 fő (bojtárok, cselédek, kocsis)",
                "intra_household_dist": "A nagycsalád mellett több béres, kocsis és cseléd él a portán; a bevétel legelőbérletekbe fordul vissza.",
                "denarii_min": 800,
                "denarii_max": 3500,
                "denarii_avg": 1500,
                "roles": "Városi főhadnagyok, esküdtek, nagyállattartó tőzsérek, a városi legelők főbérlői.",
                "wealth_notes": "Hatalmas gulyák, ménesek, több száz hold bérlemény. Mivel nincs főúri arisztokrácia, sokkal laposabb a Lorenz-görbe, mint országosan!",
                "living_standard": "Kényelmes, tehetős cívis-polgári jólét (mai PPP-n havi 900 ezer – 3,9 millió Ft), nagy tekintély a Hajdúkerületben."
            },
            {
                "tier": "6–9. decilis (Jómódú birtokos hajdúk – a város gerince)",
                "short": "6–9. decilis",
                "share_pct": 35.0,
                "income_share_pct": 42.0,
                "household_size": "5–7 fő",
                "head_count": "1 fő (szabad hajdúgazda)",
                "family_count": "4–6 fő",
                "servants_count": "0–1 fő (kisbéres)",
                "intra_household_dist": "Szabad családi gazdaság; nincs földesúri robot és kilenced, a megtermelt javak a családnál maradnak.",
                "denarii_min": 150,
                "denarii_max": 450,
                "denarii_avg": 240,
                "roles": "Teljes jogú szabad hajdúpolgárok, akik saját földön és a közös legelőkön gazdálkodnak.",
                "wealth_notes": "Belső telek, szántóföldek, 10–30 szarvasmarha/ló, saját ház és gazdasági épületek.",
                "living_standard": "Az országos jobbágyátlagnál jóval magasabb életszínvonal (mai PPP-n havi 168–506 ezer Ft); bőséges hús- és gabonafogyasztás."
            },
            {
                "tier": "3–5. decilis (Kisgazdák, céhes iparosok, számadó pásztorok)",
                "short": "3–5. decilis",
                "share_pct": 35.0,
                "income_share_pct": 23.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "A kézműves műhely vagy a kisebb földterület eltartja a családot; a közös legelő használata nagy segítség.",
                "denarii_min": 60,
                "denarii_max": 140,
                "denarii_avg": 95,
                "roles": "Kisebb birtokú hajdúk, csizmadiák, szűcsök, kovácsok, számadó pásztorok.",
                "wealth_notes": "Saját ház, kézműves műhely vagy kis földterület, néhány saját jószág.",
                "living_standard": "Szerény, de stabil polgári-paraszti megélhetés (mai PPP-n havi 67–157 ezer Ft)."
            },
            {
                "tier": "1–2. decilis (Házatlan lakók, bojtárok, cselédek)",
                "short": "Alsó 25%",
                "share_pct": 25.0,
                "income_share_pct": 11.0,
                "household_size": "2–4 fő",
                "head_count": "1 fő",
                "family_count": "1–3 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Készpénz- és természetbeni bérből (konvenció: liszt, szalonna, bocskor) élnek a gazdák szolgálatában.",
                "denarii_min": 28,
                "denarii_max": 55,
                "denarii_avg": 40,
                "roles": "Telek nélküli 'lakók', pásztorbojtárok, béresek, napszámosok, szegény özvegyek.",
                "wealth_notes": "Nincs saját hajdújoguk vagy ingatlanuk, csak személyes tárgyaik.",
                "living_standard": "A létminimum határa (mai PPP-n havi 31–62 ezer Ft), de az állattenyésztő gazdaság miatt több fehérjéhez jutottak, mint egy jobbágyfaluban."
            }
        ]
    },
"Hajdúszoboszló (1810-es évek – A nagytemplom építése)": {
        "description": "A napóleoni háborúk végi gabonakonjunktúra és a polgárosodás kezdete: a város összefogásából 1812–1817 között épül fel a monumentális klasszicista református nagytemplom, miközben a hajdúbirtokok egyre inkább koncentrálódnak.",
        "currency": "ezüstforint",
        "ppp_rate": 14500,
        "subsistence_annual": 52,
        "total_population": 11500,
        "map_center": {"lat": 47.4485, "lon": 21.3886},
        "map_zoom": 12.0,
        "locations": [
            {
                "name": "Református Nagytemplom és Belsőváros",
                "lat": 47.4488,
                "lon": 21.3915,
                "tier": "Top 1% & Top 2–10% (Városi vezetők)",
                "size": 30,
                "desc": "Az 1812–1817 között újjáépített hatalmas klasszicista templom, a városháza és a legtehetősebb hajdúbirtokosok kőházai."
            },
            {
                "name": "Belső hajdú-telkek övezete",
                "lat": 47.4430,
                "lon": 21.3840,
                "tier": "6–9. decilis (Birtokos hajdúgazdák)",
                "size": 28,
                "desc": "A szabad hajdúpolgárok módos portái, istállói és gabonás vermei – ők adták a templomépítés fuvaros és anyagi bázisát."
            },
            {
                "name": "Céhes iparos utcák és vásártér",
                "lat": 47.4525,
                "lon": 21.3965,
                "tier": "3–5. decilis (Kézművesek & Kisgazdák)",
                "size": 24,
                "desc": "A növekvő létszámú csizmadiák, szűcsök, kőművesek és asztalosok műhelyei a nagy építkezések idején."
            },
            {
                "name": "Angyalháza és a szoboszlói puszták",
                "lat": 47.4820,
                "lon": 21.3120,
                "tier": "1–2. decilis (Pásztorok & Zsellérek)",
                "size": 22,
                "desc": "A város külső legelői és tanyái, ahol a gulyások, juhászok és a birtoktalan zsellérek éltek."
            }
        ],
        "characters": [
            {
                "name": "A templomépítő városi főhadnagy",
                "tier": "Top 1%",
                "job": "Hajdúszoboszló főhadnagya, nagybirtokos gazda",
                "household_size": "12–16 fő",
                "household_avg": 14,
                "denarii_year": 3200,
                "wealth_denarii": "45 000 ezüstforint",
                "wealth_desc": "Több száz holdnyi szántó és bérelt puszta, hatalmas szürkemarha-gulya, a templomépítés fő világi szervezője.",
                "scripture": "Hajdúszoboszlói Egyházközségi Jegyzőkönyvek (1812–1817)"
            },
            {
                "name": "Városi református főlelkész",
                "tier": "Top 2–10%",
                "job": "Hajdúszoboszló vezető lelkipásztora",
                "household_size": "7–10 fő",
                "household_avg": 8.5,
                "denarii_year": 850,
                "wealth_denarii": "6 000 ezüstforint",
                "wealth_desc": "Parókia, egyházi földhasználat, a hívek termény- és pénzbeli fizetése (stóla, gabonajárandóság).",
                "scripture": "Tiszántúli Református Egyházkerületi Levéltár"
            },
            {
                "name": "Jómódú gabonakereskedő és birtokos hajdú",
                "tier": "Top 2–10%",
                "job": "Birtokos hajdúgazda (a napóleoni konjunktúra nyertese)",
                "household_size": "8–12 fő",
                "household_avg": 10,
                "denarii_year": 1100,
                "wealth_denarii": "14 000 ezüstforint",
                "wealth_desc": "150–200 hold szántó és legelő, több fogat ló és ökör; magas áron értékesített búza a hadseregnek.",
                "scripture": "Hajdúkerületi adóösszeírások"
            },
            {
                "name": "Középmódú birtokos hajdúgazda",
                "tier": "6–9. decilis",
                "job": "Szabad hajdúpolgár, szántóvető gazda",
                "household_size": "6–8 fő",
                "household_avg": 7,
                "denarii_year": 250,
                "wealth_denarii": "2 600 ezüstforint",
                "wealth_desc": "Saját belső telek, 40–60 hold szántó, 15–20 jószág; ingyenfuvarral és adománnyal segítette a templomépítést.",
                "scripture": "1815-ös templomépítési adakozási ívek"
            },
            {
                "name": "Céhes kőműves- vagy ácsmester",
                "tier": "3–5. decilis",
                "job": "Városi céhes iparos",
                "household_size": "5–6 fő",
                "household_avg": 5.5,
                "denarii_year": 115,
                "wealth_denarii": "700 ezüstforint",
                "wealth_desc": "Kis belső ház, műhely és szerszámok; a templomépítés és a polgári kőházak építése biztos munkát adott neki.",
                "scripture": "Szoboszlói céhiratok"
            },
            {
                "name": "Házatlan inkvilinus (zsellér) és napszámos",
                "tier": "1. decilis",
                "job": "Kubikos, segédmunkás, pusztai bojtár",
                "household_size": "4–5 fő",
                "household_avg": 4.5,
                "denarii_year": 36,
                "wealth_denarii": "25 ezüstforint",
                "wealth_desc": "Nincs saját hajdúbirtoka; a templom alapozásánál és téglahordásánál vállalt napszámot.",
                "scripture": "Városi lakóösszeírások"
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Városi főhadnagyok, nagybirtokos tőzsérek)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 16.0,
                "household_size": "12–18 fő",
                "head_count": "1 fő (főhadnagy / nagybirtokos)",
                "family_count": "4–6 fő",
                "servants_count": "7–11 fő (cselédek, kocsisok, béresek)",
                "intra_household_dist": "A családfő irányítja a több száz holdas gabonatermelést és a hatalmas gulyákat; a templomépítés legfőbb adakozói.",
                "denarii_min": 1800,
                "denarii_max": 5000,
                "denarii_avg": 2900,
                "roles": "Városi főhadnagyok, vezető esküdtek, a napóleoni gabonakonjunktúrán meggazdagodott nagybirtokos hajdúk.",
                "wealth_notes": "200–500 hold szántó és legelő, kőházak a főtéren, jelentős ezüsttartalékok.",
                "living_standard": "Úri-polgári jómód (mai PPP-n havi 2,1–6 millió Ft), erős helyi hatalom és mecénási szerep."
            },
            {
                "tier": "Top 2–10% (Jómódú birtokos hajdúk, lelkészek, kereskedők)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 25.0,
                "household_size": "8–12 fő",
                "head_count": "1 fő",
                "family_count": "4–6 fő",
                "servants_count": "3–5 fő (szolgáló, béres)",
                "intra_household_dist": "Családi nagybirtok-gazdálkodás; a béresek kosztot, szállást és évi bérkonvenciót kapnak.",
                "denarii_min": 450,
                "denarii_max": 1500,
                "denarii_avg": 780,
                "roles": "Városi tanácsosok, református lelkészek, tehetős gabona- és marhakereskedők.",
                "wealth_notes": "80–180 hold szántó, tágas belső telkek, több fogat ló és ökör.",
                "living_standard": "Magas cívis jólét (mai PPP-n havi 540 ezer – 1,8 millió Ft); gyermekeiket Debrecenben taníttatták."
            },
            {
                "tier": "6–9. decilis (Középmódú birtokos hajdúgazdák)",
                "short": "6–9. decilis",
                "share_pct": 35.0,
                "income_share_pct": 36.0,
                "household_size": "6–8 fő",
                "head_count": "1 fő (szabad hajdúgazda)",
                "family_count": "4–6 fő",
                "servants_count": "0–1 fő",
                "intra_household_dist": "Önálló családi gazdaság; a kollektív kiváltságok miatt mentesek a földesúri robottól, így a haszon helyben marad.",
                "denarii_min": 140,
                "denarii_max": 380,
                "denarii_avg": 230,
                "roles": "Teljes jogú szabad hajdúpolgárok, akik a nagytemplom újjáépítését ingyenfuvarral és pénzzel is támogatták.",
                "wealth_notes": "Belső hajdútelek, 30–65 hold szántó, 10–25 jószág, szekér, szőlőskert.",
                "living_standard": "Stabil parasztpolgári jólét (mai PPP-n havi 169–459 ezer Ft); az országos jobbágyátlag többszöröse."
            },
            {
                "tier": "3–5. decilis (Kisgazdák, céhes iparosok, számadó pásztorok)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 15.0,
                "household_size": "5–7 fő",
                "head_count": "1 fő",
                "family_count": "4–5 fő",
                "servants_count": "0–1 fő (inas)",
                "intra_household_dist": "A kézműves műhely és a kisebb földterület kombinációja biztosítja a család megélhetését.",
                "denarii_min": 75,
                "denarii_max": 135,
                "denarii_avg": 100,
                "roles": "Csizmadiák, szűcsök, kőművesek, ácsok, elaprózódott telkű hajdúk, számadó pásztorok.",
                "wealth_notes": "Kisebb házhely, műhely vagy 8–18 hold szántó, néhány jószág.",
                "living_standard": "Tisztes polgári-paraszti megélhetés (mai PPP-n havi 90–163 ezer Ft)."
            },
            {
                "tier": "2. decilis (Házas zsellérek, uradalmi/városi béresek)",
                "short": "2. decilis",
                "share_pct": 12.0,
                "income_share_pct": 5.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Napszámból és természetbeni járandóságból élő családok a város peremén.",
                "denarii_min": 45,
                "denarii_max": 70,
                "denarii_avg": 55,
                "roles": "Házas zsellérek, tapasztalt bojtárok, kubikosok.",
                "wealth_notes": "Kis vályogház a külvárosban, saját szántóföld nélkül.",
                "living_standard": "Létminimum körüli megélhetés (mai PPP-n havi 54–84 ezer Ft)."
            },
            {
                "tier": "1. decilis – Alsó 13% (Házatlan lakók, szegény napszámosok)",
                "short": "Alsó 13%",
                "share_pct": 13.0,
                "income_share_pct": 3.0,
                "household_size": "2–5 fő",
                "head_count": "1 fő",
                "family_count": "1–4 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Albérletben élő, alkalmi napszámból tengődő nincstelen réteg (létszámuk a népességnövekedéssel emelkedett).",
                "denarii_min": 25,
                "denarii_max": 42,
                "denarii_avg": 34,
                "roles": "Házatlan betelepülők ('lakók'), idénymunkások, idős özvegyek.",
                "wealth_notes": "Nulla ingatlanvagyon; a háború utáni gazdasági visszaesés (1816 után) őket sújtotta leginkább.",
                "living_standard": "Létminimum alatti szegénység (mai PPP-n havi 30–50 ezer Ft)."
            }
        ]
    },
    "Hajdúszoboszló (1930-as évek – Horthy-korszak & Fürdőváros)": {
        "description": "Pávai-Vajna Ferenc 1925-ös hévízfelfedezése (1927-es strandnyitás) új korszakot nyitott: a hagyományos cívis-paraszti társadalom mellett megszületett a fürdővárosi polgárság (panziótulajdonosok, orvosok, kereskedők), miközben a nagy gazdasági világválság mélyítette a birtokos gazdák és a szegényparaszti/cseléd rétegek közötti szakadékot.",
        "currency": "pengő",
        "ppp_rate": 1650,
        "subsistence_annual": 1100,
        "total_population": 17500,
        "map_center": {"lat": 47.4485, "lon": 21.3886},
        "map_zoom": 12.0,
        "locations": [
            {
                "name": "Gyógyfürdő és Fürdőtelep (Szent István park)",
                "lat": 47.4545,
                "lon": 21.4040,
                "tier": "Top 1% & Top 2–10% (Fürdőelit & Polgárság)",
                "size": 32,
                "desc": "Az 1927-ben megnyitott gyógyfürdő, a villák, panziók és nyaralók új, modern városrésze."
            },
            {
                "name": "Hősök tere és Városháza (Közigazgatási központ)",
                "lat": 47.4485,
                "lon": 21.3915,
                "tier": "Top 2–10% (Tisztviselők & Kereskedők)",
                "size": 28,
                "desc": "A polgármesteri hivatal, a takarékpénztár, az ügyvédi irodák és a belvárosi polgári üzletek."
            },
            {
                "name": "Cívis gazdaudvarok (Belső városrészek)",
                "lat": 47.4420,
                "lon": 21.3830,
                "tier": "6–9. decilis (Középparasztság)",
                "size": 28,
                "desc": "A hagyományos hajdú-leszármazott gazdacsaládok tágas, gazdasági épületekkel teli portái."
            },
            {
                "name": "Külvárosi zsellérsorok és külső tanyavilág",
                "lat": 47.4250,
                "lon": 21.3450,
                "tier": "1–2. decilis (Agrárproletárok & Cselédek)",
                "size": 26,
                "desc": "A vályogházas külvárosi utcák és a tanyasi cselédlakások, ahol a napszámosok és uradalmi/nagygazda cselédek éltek."
            }
        ],
        "characters": [
            {
                "name": "Hajdúszoboszlói nagybirtokos és malomtulajdonos",
                "tier": "Top 1%",
                "job": "500+ holdas birtokos, gőzmalom- és részvénytársasági tag",
                "household_size": "10–14 fő",
                "household_avg": 12,
                "denarii_year": 28000,
                "wealth_denarii": "380 000 pengő",
                "wealth_desc": "Több száz hold szántó, gőzmalom, belvárosi bérház, autó, több cseléd és gazdatiszt.",
                "scripture": "Hajdú vármegyei adó- és birtokösszeírások (1930-as évek)"
            },
            {
                "name": "Fürdőtelepi panziótulajdonos és fürdőorvos",
                "tier": "Top 2–10%",
                "job": "Gyógyfürdői szakorvos, villa- és panziótulajdonos",
                "household_size": "5–7 fő",
                "household_avg": 6,
                "denarii_year": 9500,
                "wealth_denarii": "85 000 pengő",
                "wealth_desc": "Modern villa a fürdőtelepen, orvosi magánrendelő, nyári vendégforgalomból származó bevétel, 2 cselédlány.",
                "scripture": "Hajdúszoboszlói Fürdőegyesületi iratok"
            },
            {
                "name": "Városi főjegyző / Gimnáziumi tanár",
                "tier": "Top 2–10%",
                "job": "Köztisztviselő / középiskolai értelmiségi",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 5400,
                "wealth_denarii": "28 000 pengő",
                "wealth_desc": "Polgári családi ház, biztos állami/városi fizetés (havi ~450 pengő), nyugdíjjogosultság, 1 cseléd.",
                "scripture": "Közszolgálati illetménytáblák (1935)"
            },
            {
                "name": "Cívis középparaszt gazda (25–40 hold)",
                "tier": "6–9. decilis",
                "job": "Önálló gazdálkodó ('módos szoboszlói gazda')",
                "household_size": "5–7 fő",
                "household_avg": 6,
                "denarii_year": 2400,
                "wealth_denarii": "22 000 pengő",
                "wealth_desc": "Téglából épült parasztpolgári ház, 30 hold saját szántó, 2–4 ló, tehenek, cséplőgép-részesedés.",
                "scripture": "1935-ös Mezőgazdasági Üzemstatisztika"
            },
            {
                "name": "Törpebirtokos kisparaszt / Kézműves (3–8 hold)",
                "tier": "3–5. decilis",
                "job": "Kisgazda vagy helyi iparos (borbély, cipész, kovács)",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 1250,
                "wealth_denarii": "5 500 pengő",
                "wealth_desc": "Kisebb családi ház, 5 hold föld vagy kis műhely; a gazdasági válság idején gyakran eladósodott.",
                "scripture": "Hajdúszoboszlói Ipartestületi jegyzőkönyvek"
            },
            {
                "name": "Summás / Napszámos agrárproletár család",
                "tier": "1. decilis",
                "job": "Idénymunkás, részes arató, uradalmi cseléd",
                "household_size": "4–6 fő",
                "household_avg": 5,
                "denarii_year": 580,
                "wealth_denarii": "450 pengő",
                "wealth_desc": "Vályogviskó a város szélén, saját föld nélkül; napi 1,5–2 pengős napszámból és nyári aratási részesedésből élt.",
                "scripture": "Szociográfiai felmérések (1930-as évek)"
            }
        ],
        "tiers": [
            {
                "tier": "Top 1% (Nagybirtokosok, malom- és banktulajdonosok)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 19.0,
                "household_size": "8–14 fő",
                "head_count": "1 fő (nagybirtokos / vállalkozó)",
                "family_count": "4–6 fő",
                "servants_count": "3–7 fő (gazdatiszt, sofőr, cselédek)",
                "intra_household_dist": "A családfő kezeli a több száz holdas birtokokat és helyi ipari részesedéseket; cselédség és uradalmi tisztek dolgoznak nekik.",
                "denarii_min": 15000,
                "denarii_max": 45000,
                "denarii_avg": 25000,
                "roles": "300–1 000+ holdas helyi földbirtokosok, gőzmalom-tulajdonosok, takarékpénztári igazgatók.",
                "wealth_notes": "Hatalmas szántóföldek, belvárosi bérházak, fürdőtelepi villák, modern mezőgazdasági gépek.",
                "living_standard": "Úri középosztályi és nagypolgári luxus (mai PPP-n havi 2–6,2 millió Ft); autó, budapesti és külföldi utazások."
            },
            {
                "tier": "Top 2–10% (Nagygazdák, fürdővárosi polgárság, tisztviselők)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 28.0,
                "household_size": "5–8 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "1–2 fő (cselédlány / béres)",
                "intra_household_dist": "Két új elit találkozása: a 50–150 holdas cívis nagygazdák és a fürdőből élő orvosok, panziósok, főtisztviselők.",
                "denarii_min": 4200,
                "denarii_max": 14000,
                "denarii_avg": 7500,
                "roles": "50–200 holdas nagygazdák ('kulákok'), fürdőorvosok, panziótulajdonosok, főjegyző, ügyvédek, gyógyszerészek.",
                "wealth_notes": "Fürdőtelepi villák és panziók, vagy 50–200 holdas gazdaságok, polgári házak.",
                "living_standard": "Magas polgári életszínvonal (mai PPP-n havi 580 ezer – 1,9 millió Ft); biztos megélhetés a válság ellenére is."
            },
            {
                "tier": "6–9. decilis (Cívis középparasztság, kistisztviselők, iparosmesterek)",
                "short": "6–9. decilis",
                "share_pct": 32.0,
                "income_share_pct": 31.0,
                "household_size": "5–7 fő",
                "head_count": "1 fő",
                "family_count": "4–6 fő",
                "servants_count": "0–1 fő (inas vagy napszámos)",
                "intra_household_dist": "Családi munkamegosztás a földeken vagy a műhelyben; a 15–45 holdas hajdúgazdák önálló árutermelők.",
                "denarii_min": 1700,
                "denarii_max": 4000,
                "denarii_avg": 2500,
                "roles": "15–45 holdas középparasztok, önálló iparosmesterek, kiskereskedők, tanítók, vasúti és postai tisztviselők.",
                "wealth_notes": "Téglából épült cívis családi ház, saját szántó, fogat, gazdasági épületek vagy üzlethelyiség.",
                "living_standard": "Stabil parasztpolgári/kispolgári életmód (mai PPP-n havi 230–550 ezer Ft); az 1929–33-as gabonaár-esés azonban sokukat megrendítette."
            },
            {
                "tier": "3–5. decilis (Törpebirtokos kisparasztok, segédek, fürdői alkalmazottak)",
                "short": "3–5. decilis",
                "share_pct": 28.0,
                "income_share_pct": 14.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "A 2–10 holdas törpebirtok már nem elég, így a családtagok napszámba vagy a fürdőtelepi építkezésekre járnak.",
                "denarii_min": 950,
                "denarii_max": 1650,
                "denarii_avg": 1250,
                "roles": "2–10 holdas kisparasztok, ipari segédek, gyári/malmi munkások, fürdői és vendéglátós alkalmazottak.",
                "wealth_notes": "Kisebb családi ház, néhány hold föld vagy konyhakert, 1-2 jószág.",
                "living_standard": "Létminimum körüli megélhetés (mai PPP-n havi 130–225 ezer Ft); erős takarékoskodás mellett biztosított alapvető szükségletek."
            },
            {
                "tier": "1–2. decilis (Agrárproletárok, summások, cselédek – a 'hárommillió koldus' rétege)",
                "short": "Alsó 30%",
                "share_pct": 30.0,
                "income_share_pct": 8.0,
                "household_size": "4–6 fő",
                "head_count": "1 fő",
                "family_count": "3–5 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Földtelen családok: a férfiak aratáskor és kubikoláskor, az asszonyok és gyerekek kapáláskor keresnek napi néhány pengőt.",
                "denarii_min": 420,
                "denarii_max": 900,
                "denarii_avg": 640,
                "roles": "Földtelen napszámosok, summások, cselédek, kubikosok, alkalmi építőmunkások.",
                "wealth_notes": "Vályogház a város peremén vagy tanyasi cselédlakás, saját föld és tartalék nélkül.",
                "living_standard": "Létminimum alatti szegénység (mai PPP-n havi 58–124 ezer Ft); a téli hónapokban súlyos munkanélküliség és nélkülözés."
            }
        ]
    },

    "Hajdúszoboszló (1970-es évek – Kádár-korszak & Tömegturizmus)": {
        "description": "A 'gulyáskommunizmus' és a tömegturizmus fénykora: a téeszesítés lezárult, megjelent a földgáz- és kőolajipar, a gyógyfürdő köré SZOT- és vállalati üdülősor épült, a lakosság jövedelmét pedig a második gazdaság (háztáji és nyári fizetővendég-szolgálat) dobta meg.",
        "currency": "korabeli forint",
        "ppp_rate": 115,
        "subsistence_annual": 22000,
        "total_population": 23500,
        "map_center": {"lat": 47.4485, "lon": 21.3886},
        "map_zoom": 12.0,
        "locations": [
            {
                "name": "Üdülőövezet (SZOT- és vállalati üdülők, Gyógyfürdő)",
                "lat": 47.4545,
                "lon": 21.4040,
                "tier": "Top 1% & Top 2–10% (Vezetők & Vendéglátósok)",
                "size": 32,
                "desc": "A szakszervezeti (SZOT) és nagyvállalati üdülőpaloták, éttermek és a nyári szezonban több százezer vendéget fogadó strand."
            },
            {
                "name": "Belvárosi lakótelepek és Tanácsháza",
                "lat": 47.4485,
                "lon": 21.3915,
                "tier": "Top 2–10% & 6–9. decilis (Értelmiség & Szakmunkások)",
                "size": 28,
                "desc": "Az új, összkomfortos panellakások, a városi tanács, a kórház, a gimnázium és a szolgáltató központok."
            },
            {
                "name": "Kertvárosi családi házas övezet ('Kockaházak')",
                "lat": 47.4420,
                "lon": 21.3830,
                "tier": "6–9. decilis (Háztájizók & Szobakiadók)",
                "size": 30,
                "desc": "A 'Kádár-kockák' világa: a családok nyáron az udvari nyári konyhába költöztek, a szobákat pedig kiadták a nyaralóknak."
            },
            {
                "name": "Téesz-majorok és külső telepek",
                "lat": 47.4280,
                "lon": 21.3500,
                "tier": "1–5. decilis (Segédmunkások & Kisnyugdíjasok)",
                "size": 24,
                "desc": "A mezőgazdasági termelőszövetkezetek üzemei, valamint a még közművesítésre váró külső utcák és tanyák."
            }
        ],
        "characters": [
            {
                "name": "Nagyvállalati / Téeszelnök és pártfunkcionárius",
                "tier": "Top 1%",
                "job": "Gyógyfürdő- vagy Tsz-elnök, városi tanácselnök",
                "household_size": "3–4 fő",
                "household_avg": 3.5,
                "denarii_year": 135000,
                "wealth_denarii": "850 000 korabeli forint",
                "wealth_desc": "Havi 8–10 ezer Ft vezetői fizetés + prémium, szolgálati Lada/Volga, modern családi ház, balatoni vagy helyi üdülési kiváltság.",
                "scripture": "Hajdú-Bihar megyei tanácsi és bértáblázatok (1975)"
            },
            {
                "name": "Fürdőorvos / Szállodaigazgató / Maszek vendéglős",
                "tier": "Top 2–10%",
                "job": "Reumatológus főorvos vagy magánkisiparos (maszek)",
                "household_size": "3–4 fő",
                "household_avg": 3.5,
                "denarii_year": 95000,
                "wealth_denarii": "600 000 korabeli forint",
                "wealth_desc": "Alapfizetés + hálapénz vagy nyári vendéglátós bevétel, saját Wartburg/Zsiguli személyautó, kétszintes családi ház.",
                "scripture": "KSH jövedelmi felmérések (1970-es évek)"
            },
            {
                "name": "Kőolaj- és földgázipari szakmunkás (KFH / Alföldi Kőolaj)",
                "tier": "6–9. decilis",
                "job": "Fúrómester, gépész (a helyi szénhidrogén-ipar dolgozója)",
                "household_size": "4 fő",
                "household_avg": 4,
                "denarii_year": 68000,
                "wealth_denarii": "320 000 korabeli forint",
                "wealth_desc": "Kiemelt ipari bérezés (két keresővel havi ~5 500–6 000 Ft), OTP-kölcsönből épült Kádár-kocka, Trabant vagy Lada.",
                "scripture": "Ipari bérstatisztikák (1970-es évek)"
            },
            {
                "name": "Téesz-tag család (háztájival és nyári szobakiadással)",
                "tier": "6–9. decilis",
                "job": "Mezőgazdasági szakmunkás és háztáji gazdálkodó",
                "household_size": "4–5 fő",
                "household_avg": 4.5,
                "denarii_year": 62000,
                "wealth_denarii": "350 000 korabeli forint",
                "wealth_desc": "A téesz-bér mellett háztáji fóliasátor, sertéshizlalás és nyári szobakiadás (IBUSZ / maszek) adta a jövedelem felét.",
                "scripture": "Hajdúszoboszlói helytörténeti monográfiák"
            },
            {
                "name": "Pedagógus / Kórházi ápolónő házaspár",
                "tier": "3–5. decilis",
                "job": "Általános iskolai tanár és egészségügyi dolgozó",
                "household_size": "3–4 fő",
                "household_avg": 3.5,
                "denarii_year": 48000,
                "wealth_denarii": "180 000 korabeli forint",
                "wealth_desc": "Két állami alapfizetés (fejenként havi ~2 000–2 300 Ft), tanácsi vagy szövetkezeti lakás, kiszámítható, szerény polgári lét.",
                "scripture": "Közalkalmazotti bértáblák (1975)"
            },
            {
                "name": "Egyedülálló kisnyugdíjas (volt téesz-tag / zsellér)",
                "tier": "1. decilis",
                "job": "Nyugdíjas (alacsony szolgálati idővel)",
                "household_size": "1–2 fő",
                "household_avg": 1.5,
                "denarii_year": 16500,
                "wealth_denarii": "65 000 korabeli forint",
                "wealth_desc": "Havi 1 200–1 500 Ft-os kisnyugdíj (az 1975-ös nyugdíjegységesítés előtt nagyon alacsony volt); kiskertből egészítette ki.",
                "scripture": "KSH nyugdíjstatisztikák (1970-es évek)"
            }
        ],

        "tiers": [
            {
                "tier": "Top 1% (Párt- és tanácsi vezetők, nagyvállalati igazgatók, csúcsmaszekok)",
                "short": "Top 1%",
                "share_pct": 1.0,
                "income_share_pct": 6.5,
                "household_size": "3–4 fő",
                "head_count": "1 fő",
                "family_count": "2–3 fő",
                "servants_count": "0 fő (nincs házi cselédség)",
                "intra_household_dist": "Kétkeresős vezetői háztartások; a hivatalos bér mellett prémiumok, szolgálati autó és kapcsolati tőke (kiutalások) emelik ki őket.",
                "denarii_min": 110000,
                "denarii_max": 180000,
                "denarii_avg": 135000,
                "roles": "Városi tanácselnök, párttitkár, gyógyfürdő- és tsz-elnökök, kőolajipari főmérnökök, legsikeresebb maszek vendéglátósok.",
                "wealth_notes": "Történelmi mélyponton a vagyoni olló: nincs nagybirtok vagy gyár a kezükben, de modern villa, Lada/Volga és nyaraló jellemzi őket.",
                "living_standard": "Kádár-kori elit életszínvonal (mai PPP-n havi 1–1,7 millió Ft); nyugati utazási lehetőség, hiánycikkekhez való hozzáférés."
            },
            {
                "tier": "Top 2–10% (Fürdőorvosok, műszaki értelmiség, tehetős háztájizók és szobakiadók)",
                "short": "Top 2–10%",
                "share_pct": 9.0,
                "income_share_pct": 18.5,
                "household_size": "3–5 fő",
                "head_count": "1 fő",
                "family_count": "2–4 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Az állami főállás mellett a 'második gazdaság' (nyári fizetővendéglátás, fóliasátras zöldségtermesztés, hálapénz) duplázza meg a bevételt.",
                "denarii_min": 75000,
                "denarii_max": 108000,
                "denarii_avg": 88000,
                "roles": "Fürdőorvosok, gyógyszerészek, olajipari vezetők, sikeres maszek kisiparosok, nagy kapacitású szobakiadó családok.",
                "wealth_notes": "Kétszintes családi ház az üdülőövezet közelében, személygépkocsi (Zsiguli, Wartburg, Skoda), OTP-betétkönyv.",
                "living_standard": "Jómódú polgári-szocialista jólét (mai PPP-n havi 715 ezer – 1,03 millió Ft); színes tévé, hűtő, automata mosógép, belföldi és szocialista külföldi nyaralások."
            },
            {
                "tier": "6–9. decilis (Ipari szakmunkások, téesz-dolgozók, közalkalmazottak)",
                "short": "6–9. decilis",
                "share_pct": 45.0,
                "income_share_pct": 47.0,
                "household_size": "3–5 fő",
                "head_count": "1 fő",
                "family_count": "2–4 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Klasszikus kétkeresős modell: férj és feleség egyaránt teljes munkaidőben dolgozik, délután pedig a háztájiban vagy a házépítésen tevékenykednek.",
                "denarii_min": 46000,
                "denarii_max": 74000,
                "denarii_avg": 58000,
                "roles": "Kőolaj- és földgázipari munkások, gyógyfürdői és SZOT-üdülői dolgozók, téesz-tagok, tanárok, hivatalnokok.",
                "wealth_notes": "Kádár-kocka családi ház vagy szövetkezeti lakás, Trabant/Kispolski, kiskert és baromfiudvar.",
                "living_standard": "A Kádár-kor széles középosztálya (mai PPP-n havi 440–710 ezer Ft); teljes létbiztonság, ingyenes egészségügy és oktatás, államilag támogatott rezsi."
            },
            {
                "tier": "3–5. decilis (Segédmunkások, fiatal pályakezdők, nagycsaládos kisbérűek)",
                "short": "3–5. decilis",
                "share_pct": 30.0,
                "income_share_pct": 21.0,
                "household_size": "4–5 fő",
                "head_count": "1 fő",
                "family_count": "3–4 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Alacsonyabb alapbérek (havi 1 800–2 200 Ft/fő) és kevesebb mellékjövedelem; a GYES és a családi pótlék fontos kiegészítés.",
                "denarii_min": 30000,
                "denarii_max": 45000,
                "denarii_avg": 38000,
                "roles": "Betanított és segédmunkások, bolti eladók, takarítók, kisgyermekes fiatal párok.",
                "wealth_notes": "Régi parasztház vagy tanácsi bérlakás, alapvető háztartási gépek, autó nélkül.",
                "living_standard": "Szerény, de kiszámítható megélhetés (mai PPP-n havi 285–430 ezer Ft); nincs munkanélküliség, de kevés a megtakarítás."
            },
            {
                "tier": "1–2. decilis (Kisnyugdíjasok, volt téesz-tagok, egyedülálló idősek)",
                "short": "Alsó 15%",
                "share_pct": 15.0,
                "income_share_pct": 7.0,
                "household_size": "1–2 fő",
                "head_count": "1 fő",
                "family_count": "0–1 fő",
                "servants_count": "0 fő",
                "intra_household_dist": "Kizárólag az állami nyugdíjból és a ház körüli kiskert terményeiből élő idős háztartások.",
                "denarii_min": 14000,
                "denarii_max": 29000,
                "denarii_avg": 21000,
                "roles": "Alacsony nyugdíjú volt parasztok (akik későn léptek be a téeszbe), rokkantnyugdíjasok, egyedülálló özvegyek.",
                "wealth_notes": "Régi vályog- vagy téglaház, kiskert, szerény berendezés.",
                "living_standard": "Létminimum körüli vagy alatti szint (mai PPP-n havi 134–278 ezer Ft); a Kádár-kor rejtett szegénysége elsősorban az időseket érintette."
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
below_sub_pct = df[df["Mai PPP havi átlag (Ft)"] <= subsistence_huf_monthly * 1.15]["Népesség (%)"].sum()

col1.metric("Becsült össznépesség", f"{fmt_num(era['total_population'])} fő")
col2.metric("Létminimum (5-6 fős család)", f"{era['subsistence_annual']} {era['currency']}/év", f"~{fmt_num(subsistence_huf_monthly)} Ft/hó PPP")
col3.metric("Létminimum alatt / határán élők", f"{below_sub_pct:.0f}%", "A népesség arányában")

# --- ÖNELLÁTÁSI ÉS ÉLETMÓD-KORREKCIÓ (INTERAKTÍV) ---
base_multiplier = 1.25 if "1970-es" in selected_era_name else (1.5 if "1930-as" in selected_era_name else 2.3)

with st.expander("🌾 Önellátási és életmód-kalkulátor (Valós fogyasztási érték)", expanded=False):
    st.markdown(f"""
    A nyers PPP-forintösszegek **gabona- és bérparitáson** alapulnak. A korábbi századokban azonban a háztartások 
    fogyasztásának jelentős része (saját termelésű élelmiszer, saját építésű vályogház, nulla villany-/gáz-/telefonszámla) 
    **nem jelent meg pénzforgalomban**.
    """)
    
    adjusted_test_huf = test_monthly_huf * base_multiplier
    adjusted_sub_huf = subsistence_huf_monthly * base_multiplier
    
    c_exp1, c_exp2 = st.columns(2)
    c_exp1.metric(
        f"Korrigált létminimum (~{base_multiplier}×)",
        f"{fmt_num(adjusted_sub_huf)} Ft/hó",
        f"Nyers PPP: {fmt_num(subsistence_huf_monthly)} Ft/hó"
    )
    c_exp2.metric(
        "Tesztelt jövedelmed korrigált értéke",
        f"{fmt_num(adjusted_test_huf)} Ft/hó",
        f"Nyers tesztösszeg: {fmt_num(test_monthly_huf)} Ft/hó"
    )


# --- FÜLEK (TABS) ---
is_biblical = any(k in selected_era_name for k in ["Izrael", "Kánaán", "Palesztina"])
tab5_label = "📜 Bibliai szereplők" if is_biblical else "📜 Korabeli szereplők"

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📐 Vagyoni olló (Lorenz & Treemap)",
    "🔺 Társadalmi piramis",
    "🗺️ Földrajzi eloszlás (Térkép)",
    "🔍 Rétegek részletes elemzése",
    tab5_label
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

    # Sávfüggő önellátási szorzó meghatározása
    tier_name_lower = tier_row["Társadalmi sáv"].lower()
    if "1970-es" in selected_era_name:
        tier_mult = 1.25 if "6–9" in tier_name_lower else 1.15
    elif "1930-as" in selected_era_name:
        tier_mult = 1.6 if any(w in tier_name_lower for w in ["paraszt", "proletár", "zsellér"]) else 1.2
    else:
        # Preindusztriális korszakok: a falusi rétegeknél magas (2.3x), a városi/elit rétegeknél alacsonyabb (1.2x)
        if any(w in tier_name_lower for w in ["top 1%", "top 2–10%"]):
            tier_mult = 1.15
        elif any(w in tier_name_lower for w in ["jobbágy", "paraszt", "hajdú", "zsellér", "pásztor", "decilis"]):
            tier_mult = 2.3
        else:
            tier_mult = 1.5

    real_monthly_huf = int(tier_row['Mai PPP havi átlag (Ft)'] * tier_mult)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Népességarány", f"{tier_row['Népesség (%)']}%", f"~{fmt_num(tier_row['Becsült létszám (fő)'])} fő")
    c2.metric("Háztartás mérete", tier_row["Háztartás mérete"])
    c3.metric(f"Éves nettó ({era['currency']})", tier_row[f"Éves nettó ({era['currency']})"])
    c4.metric(
        "Nyers PPP / hó",
        fmt_huf_short(tier_row['Mai PPP havi átlag (Ft)']),
        f"{fmt_num(tier_row['Mai PPP havi átlag (Ft)'])} Ft"
    )
    c5.metric(
        f"Valós fogyasztás ({tier_mult}×)",
        fmt_huf_short(real_monthly_huf) + "/hó",
        f"~{fmt_num(real_monthly_huf)} Ft (önellátással)"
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
    if is_biblical:
        st.subheader("📜 Bibliai szereplők társadalmi és vagyoni besorolása")
        st.markdown("A szentírási szövegek gazdasági utalásai alapján becsült nettó jövedelmi, háztartási és vagyoni adatok.")
    else:
        st.subheader("📜 Korabeli szereplők társadalmi és vagyoni besorolása")
        st.markdown("Történelmi források, adóösszeírások és levéltári adatok alapján becsült nettó jövedelmi, háztartási és vagyoni adatok.")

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
    source_label = "Bibliai hely" if is_biblical else "Forrás"
    st.info(f"**Szakma / státusz:** {c_row['job']} | **Saccolt nettó vagyon:** {c_row['wealth_denarii']} *({source_label}: {c_row['scripture']})*")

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
