# -*- coding: utf-8 -*-
"""
Proširena baza informativno-edukativnih smernica (suplementi i terapijski pravci / grupe lekova)
za 24 kliničko-laboratorijske oblasti u aplikaciji ANALIZA ZDRAVLJA PRO.
"""

UPZORENJE_OPSTE = (
    "Informativno-edukativni prikaz suplemenata i terapijskih grupa lekova prema zabeleženim "
    "odstupanjima ili unetim simptomima. Ne predstavlja recept ni zamenu za pregled i odluku ordinirajućeg lekara."
)

PROSIRENE_SMERNICE_OBLASTI = [
    {
        "id": "anemija_gvozdje",
        "oblast": "1. Sideropenija i mikrocitna anemija (nizak Hemoglobin, Eritrociti, MCV, Gvožđe, Feritin)",
        "kljucni_parametri": ["Hemoglobin", "Eritrociti", "MCV", "MCH", "MCHC", "Gvozdje", "Feritin"],
        "uslov": "nizak",
        "simptomi_kljucne_reci": ["anemij", "malokrv", "umor", "bledil", "gvožđ", "gvozdj"],
        "suplementi": [
            "Gvožđe (bisglicinat, fumarat ili sulfat — 30–100 mg elementarnog Fe dnevno, najbolje uz vitamin C i odvojeno 2 sata od kafe, čaja i kalcijuma)",
            "Vitamin C (250–500 mg uz dozu gvožđa radi značajno bolje resorpcije u dvanaestopalačnom crevu)",
            "Laktoferin (100–200 mg dnevno — poboljšava iskorišćavanje gvožđa uz manju iritaciju želuca)",
            "Bakar (1–2 mg dnevno kod dugotrajne suplementacije gvožđem ili cinkom)",
        ],
        "grupe_lekova": [
            "Oralni antianemici na bazi dvovalentnog ili trovalentnog gvožđa (fero-sulfat, fero-fumarat, gvožđe-polimaltozni kompleks)",
            "Parenteralni preparati gvožđa (intravenska primena isključivo u zdravstvenoj ustanovi kod teške anemije ili nepodnošenja oralnih lekova)",
        ],
        "napomena": "Pre uvođenja terapije gvožđem obavezno proveriti feritin i razjasniti uzrok gubitka ili smanjene apsorpcije gvožđa.",
    },
    {
        "id": "megaloblastna_b12_folat",
        "oblast": "2. Makrocitna sklonost / deficit vitamina B12 i folata (povišen MCV, nizak B12 ili Folna kiselina)",
        "kljucni_parametri": ["MCV", "Vitamin B12", "Folna kiselina", "Homocistein"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["trnjenj", "b12", "foln", "neuropat"],
        "suplementi": [
            "Vitamin B12 (metilkobalamin ili cijanokobalamin 500–1000 mcg dnevno, sublingvalno ili oralno)",
            "Aktivni folat (L-metilfolat / 5-MTHF 400–800 mcg dnevno — posebno važan kod MTHFR polimorfizma)",
            "Vitamin B6 (piridoksal-5-fosfat 10–25 mg dnevno u sklopu B-kompleksa za regulaciju homocisteina)",
        ],
        "grupe_lekova": [
            "Parenteralni cijanokobalamin / hidroksokobalamin (intramuskularne injekcije kod perniciozne anemije ili malapsorpcije)",
            "Terapijske doze folne kiseline (5 mg po preporuci hematologa ili ginekologa)",
        ],
        "napomena": "Dugotrajna primena metformina ili inhibitora protonske pumpe (PPI) često snižava nivo vitamina B12.",
    },
    {
        "id": "glikemija_insulinska",
        "oblast": "3. Poremećaj glikoregulacije i insulinska rezistencija (povišena Glukoza, HbA1c, Insulin, HOMA-IR)",
        "kljucni_parametri": ["Glukoza", "HbA1c", "Insulin", "HOMA-IR"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["šećer", "secer", "dijabet", "insulin", "žeđ", "zedj"],
        "suplementi": [
            "Berberin HCl (500 mg 2–3 puta dnevno neposredno pre obroka — aktivira AMPK put)",
            "Mio-inozitol i D-hiro-inozitol (2000–4000 mg dnevno kod insulinske rezistencije i PCOS-a)",
            "Hrom pikolinat (200–400 mcg dnevno) i Alfa-lipoinska kiselina (300–600 mg dnevno)",
            "Magnezijum glicinat ili malat (300–400 mg dnevno) i rastvorljiva vlakna (psilijum pre obroka)",
        ],
        "grupe_lekova": [
            "Bigvanidi (metformin — osnovni lek prve linije za insulinsku rezistenciju i dijabetes tip 2)",
            "SGLT2 inhibitori (empagliflozin, dapagliflozin) i GLP-1 agonisti (semaglutid, liraglutid) po proceni endokrinologa",
            "DPP-4 inhibitori i derivati sulfonilureje (uz nadzor lekara zbog rizika od hipoglikemije)",
        ],
        "napomena": "Kombinacija berberina ili alfa-lipoinske kiseline sa antidijabeticima zahteva praćenje glikemije.",
    },
    {
        "id": "dislipidemija_holesterol",
        "oblast": "4. Dislipidemija i kardiovaskularni rizik (povišen Ukupni holesterol, LDL, Non-HDL, ApoB)",
        "kljucni_parametri": ["Holesterol ukupni", "LDL holesterol", "Non-HDL holesterol"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["holesterol", "masnoć", "masnoc", "ateroskler"],
        "suplementi": [
            "Biljni steroli i stanoli (1.5–2.4 g dnevno uz glavne obroke — smanjuju crevnu apsorpciju holesterola)",
            "Bergamot polifenolni ekstrakt (500–1000 mg dnevno) ili ekstrakt crvenog pirinča (monakolin K < 3 mg po regulativi EU/RS)",
            "Rastvorljiva beta-glukan vlakna iz ovsa i psilijum (5–10 g dnevno)",
            "Koenzim Q10 (ubihinol 100–200 mg dnevno — naročito kod osoba koje uzimaju statine)",
        ],
        "grupe_lekova": [
            "Inhibitori HMG-CoA reduktaze — statini (atorvastatin, rosuvastatin, simvastatin)",
            "Inhibitori apsorpcije holesterola (ezetimib) i PCSK9 inhibitori kod visokog kardiovaskularnog rizika",
        ],
        "napomena": "Ne kombinovati preparate crvenog pirinča (monakolin K) sa propisanim statinima bez saglasnosti lekara.",
    },
    {
        "id": "hipertrigliceridemija",
        "oblast": "5. Povišeni trigliceridi i nizak HDL (visoki Trigliceridi, nizak HDL holesterol)",
        "kljucni_parametri": ["Trigliceridi", "HDL holesterol"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["triglicerid", "masna jetra"],
        "suplementi": [
            "Visokoprečišćene Omega-3 masne kiseline (EPA + DHA 2000–4000 mg dnevno uz obrok sa mastima)",
            "Niacin (vitamin B3 u obliku inozitol heksanikotinata — po savetu lekara)",
            "L-karnitin (1000–2000 mg dnevno) i berberin za podršku oksidaciji masnih kiselina",
        ],
        "grupe_lekova": [
            "Fibrati (fenofibrat) — lekovi izbora kod izražene hipertrigliceridemije (> 5.6 mmol/L radi prevencije pankreatitisa)",
            "Receptni etil-estri omega-3 masnih kiselina (ikozapent-etil)",
        ],
        "napomena": "Potpuno izbacivanje alkohola, fruktoznih sirupa i prostih šećera najbrže spušta trigliceride.",
    },
    {
        "id": "jetra_hepatoprotekcija",
        "oblast": "6. Opterećenje jetre i masna jetra — MASLD/NAFLD (povišeni AST, ALT, GGT, Bilirubin)",
        "kljucni_parametri": ["AST", "ALT", "GGT", "Bilirubin ukupni", "Bilirubin direktni", "Alkalna fosfataza"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["jetr", "transaminaz", "žuč", "zuc", "bilirubin"],
        "suplementi": [
            "Silimarin — standardizovani ekstrakt semena sikavice (140–420 mg silimarina dnevno)",
            "Esencijalni fosfolipidi (fosfatidilholin 600–1800 mg dnevno) i holin bitartarat",
            "N-acetilcistein — NAC (600–1200 mg dnevno kao prekursor glutationa)",
            "Ekstrakt lista artičoke (cinarin) i TUDCA kod zastoja žuči (uz konsultaciju gastroenterologa)",
        ],
        "grupe_lekova": [
            "Hepatoprotektivni lekovi (silimarin u terapijskim dozama, esencijalni fosfolipidi, ademethionin)",
            "Ursodeoksiholna kiselina (UDCA) kod holestaze, bilijarnog mulja i određenih oblika steatohepatitisa",
        ],
        "napomena": "Kod naglog skoka transaminaza (> 3x iznad gornje granice) neophodni su virusološki markeri (HBsAg, anti-HCV) i ultrazvuk abdomena.",
    },
    {
        "id": "bubrezi_funkcija",
        "oblast": "7. Bubrežna funkcija i azotne materije (povišeni Kreatinin, Urea, snižen eGFR)",
        "kljucni_parametri": ["Kreatinin", "Urea", "eGFR", "Proteini ukupni", "Albumin"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["bubreg", "kreatinin", "urea", "oticanj"],
        "suplementi": [
            "Ekstrakt lista koprive i lista breze (blaga podrška diurezi kod očuvane filtracije, uz oprez kod kalijuma)",
            "Omega-3 masne kiseline i koenzim Q10 za endotelnu zaštitu bubrežnih krvnih sudova",
            "Izbegavati visoke doze vitamina C (> 1000 mg/dan zbog oksalata), nesteroidne antireumatike i neproverene proteinske suplemente",
        ],
        "grupe_lekova": [
            "ACE inhibitori i blokatori angiotenzinskih receptora (ARB) — nefroprotektivna terapija kod proteinurije i hipertenzije",
            "SGLT2 inhibitori (dapagliflozin, empagliflozin) i finerenon za usporavanje progresije hronične bubrežne bolesti",
        ],
        "napomena": "Svaki suplement kod povišenog kreatinina ili eGFR < 60 ml/min mora odobriti nefrolog.",
    },
    {
        "id": "urinarni_infekcije_pesak",
        "oblast": "8. Urinarni trakt, pesak i sklonost infekcijama (Leukociti/Nitriti/Bakterije/Kristali u urinu)",
        "kljucni_parametri": ["Specificna tezina urina", "pH urina", "Leukociti u urinu", "Eritrociti u urinu"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["urin", "bešik", "besik", "pečenj", "pecenj", "mokrenj", "pesak", "kamen"],
        "suplementi": [
            "D-manoza (2000 mg 1–2 puta dnevno kod E. coli iritacija mokraćnih puteva)",
            "Standardizovani ekstrakt američke brusnice (minimum 36 mg proantocijanidina — PAC dnevno)",
            "Čaj od lista breze, rastavića, kukuruzne svile ili uve (uvu koristiti kratkotrajno uz alkalizaciju urina)",
            "Urinarni probiotici (Lactobacillus rhamnosus GR-1 i Lactobacillus reuteri RC-14)",
        ],
        "grupe_lekova": [
            "Uroantiseptici i antibiotici prema antibiogramu urinokulture (fosfomicin, nitrofurantoin, cefalosporini, fluorohinoloni)",
            "Biljni kombinovani uroantiseptici i spazmolitici kod bubrežnih kolika",
        ],
        "napomena": "Pre uzimanja antibiotika poželjno je dati prvi jutarnji urin za urinokulturu.",
    },
    {
        "id": "giht_mokracna_kiselina",
        "oblast": "9. Hiperurikemija i sklonost gihtu (povišena Mokraćna kiselina)",
        "kljucni_parametri": ["Mokracna kiselina"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["giht", "mokraćn", "mokracn", "palac", "otok zglob"],
        "suplementi": [
            "Ekstrakt kisele višnje — Tart Cherry (500–1000 mg dnevno — pomaže snižavanju mokraćne kiseline i smirivanju upale)",
            "Vitamin C (500 mg dnevno — blagi urikozurični efekat preko bubrežnih tubula)",
            "Kvercetin (500 mg dnevno) i kalijum-citrat za blagu alkalizaciju urina (sprečava uratne kamence)",
        ],
        "grupe_lekova": [
            "Inhibitori ksantin-oksidaze (alopurinol, febuksostat) za dugoročno snižavanje sinteze mokraćne kiseline",
            "Akutna antiinflamatorna terapija napada gihta (kolhicin, NSAIL ili kratkotrajni kortikosteroidi po nalogu reumatologa)",
        ],
        "napomena": "Alopurinol se nikada ne uvodi niti naglo prekida usred akutnog napada gihta bez saveta lekara.",
    },
    {
        "id": "stitna_zlezda_hipo",
        "oblast": "10. Usporen rad štitne žlezde — hipotireoza / Hašimoto (povišen TSH, snižen FT4/FT3, Anti-TPO)",
        "kljucni_parametri": ["TSH", "FT4", "FT3", "Anti-TPO", "Anti-TG"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["štitn", "stitn", "hašimoto", "hasimoto", "tsh", "hipotireoz"],
        "suplementi": [
            "Selen (L-selenometionin 100–200 mcg dnevno — smanjuje titar Anti-TPO antitela i pomaže konverziju T4 u T3)",
            "Cink (15–25 mg dnevno) i Vitamin D3 (2000–4000 IJ dnevno uz K2)",
            "Mio-inozitol (600 mg dnevno u kombinaciji sa selenom za podršku TSH signalizaciji)",
            "Oprez sa jodom: kod autoimunog Hašimoto tireoiditisa izbegavati visoke doze kelpa i joda bez preporuke endokrinologa",
        ],
        "grupe_lekova": [
            "Supstituciona terapija hormonima štitne žlezde (levotiroksin — uzima se ujutru na prazan stomak, 30–60 min pre kafe, hrane, gvožđa i kalcijuma)",
        ],
        "napomena": "Suplemente gvožđa, kalcijuma i magnezijuma odvojiti najmanje 4 sata od jutarnje doze levotiroksina.",
    },
    {
        "id": "stitna_zlezda_hiper",
        "oblast": "11. Ubrzan rad štitne žlezde — hipertireoza (snižen TSH, povišen FT4/FT3)",
        "kljucni_parametri": ["TSH", "FT4", "FT3"],
        "uslov": "nizak",
        "simptomi_kljucne_reci": ["hipertireoz", "lupanje srca", "preznojavanj"],
        "suplementi": [
            "L-karnitin (1000–2000 mg dnevno — pomaže ublažavanju perifernih simptoma viška tiroidnih hormona)",
            "Matičnjak (Melissa officinalis) i magnezijum glicinat za smirivanje nervne napetosti i tahikardije",
            "Kalcijum i vitamin D3 za zaštitu koštane gustine kod produžene hipertireoze",
        ],
        "grupe_lekova": [
            "Tireostatici (tiamazol / metimazol, propiltiouracil) — isključivo pod strogim nadzorom endokrinologa",
            "Beta-blokatori (propranolol, bisoprolol) za kontrolu ubrzanog pulsa i tremora",
        ],
        "napomena": "Nizak TSH uz povišen FT4/FT3 zahteva hitan endokrinološki pregled i kontrolu krvne slike.",
    },
    {
        "id": "upalni_markeri_imunitet",
        "oblast": "12. Povišeni upalni markeri i pad imuniteta (povišen CRP, Sedimentacija, Leukociti, Fibrinogen)",
        "kljucni_parametri": ["CRP", "Sedimentacija", "Leukociti", "Fibrinogen", "Feritin"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["upal", "temperatur", "infekcij", "imunitet", "prehlad", "crp"],
        "suplementi": [
            "Vitamin D3 (2000–4000 IJ dnevno) + Vitamin C (500–1000 mg podeljeno u 2 doze) + Cink (15–30 mg dnevno)",
            "Beta-1,3/1,6-D-glukan (250–500 mg dnevno) i ekstrakt gljive Veselka / Reishi za imunomodulaciju",
            "Kurkumin sa piperinom ili fosfolipidni kurkumin (500–1000 mg dnevno) i Omega-3 kod hronične tihe inflamacije",
        ],
        "grupe_lekova": [
            "Ciljani antibiotici (isključivo kod dokazane bakterijske infekcije po proceni lekara)",
            "Antipiretici i antiinflamatorni lekovi (paracetamol, ibuprofen) za simptomatsko snižavanje temperature",
        ],
        "napomena": "Izrazito visok CRP (> 50–100 mg/L) ili skok leukocita sa neutrofilijom zahteva pregled lekara istog dana.",
    },
    {
        "id": "vitamin_d_kosti",
        "oblast": "13. Deficit vitamina D, osteopenija i zdravlje kostiju (nizak Vitamin D, Kalcijum, povišen PTH)",
        "kljucni_parametri": ["Vitamin D", "Kalcijum", "Fosfor", "Alkalna fosfataza"],
        "uslov": "nizak",
        "simptomi_kljucne_reci": ["vitamin d", "osteoporoz", "osteopen", "kost", "prelom"],
        "suplementi": [
            "Vitamin D3 — holekalciferol (2000–5000 IJ dnevno u uljanim kapima ili kapsulama uz obrok sa mastima)",
            "Vitamin K2 — MK-7 (90–180 mcg dnevno — usmerava kalcijum u kosti umesto u zidove krvnih sudova)",
            "Magnezijum (300 mg dnevno — neophodan kofaktor za aktivaciju vitamina D u jetri i bubrezima)",
            "Kalcijum citrat (500 mg dnevno samo ako unos mlečnih proizvoda i hrane nije dovoljan)",
        ],
        "grupe_lekova": [
            "Visokodozni receptni holekalciferol (ampule/kapsule 20.000–50.000 IJ nedeljno po šemi lekara)",
            "Antiresorptivna terapija kod osteoporoze (bisfosfonati — alendronat, ibandronat; denosumab)",
        ],
        "napomena": "Nivo 25-OH vitamina D proveriti ponovo 8–12 nedelja nakon početka suplementacije.",
    },
    {
        "id": "elektroliti_magnezijum_kalijum",
        "oblast": "14. Disbalans elektrolita, grčevi i zamor mišića (nizak Magnezijum, Kalijum, Natrijum)",
        "kljucni_parametri": ["Magnezijum", "Kalijum", "Natrijum", "Hloridi"],
        "uslov": "nizak",
        "simptomi_kljucne_reci": ["grč", "grc", "elektrolit", "kalijum", "magnezijum", "preskakanje srca"],
        "suplementi": [
            "Magnezijum bisglicinat ili citrat (300–400 mg dnevno, najbolje uveče)",
            "Kalijum iz hrane (banana, avokado, krompir, spanać, paradajz) ili blagi elektrolitni rastvori za rehidraciju",
            "Taurin (500–1000 mg dnevno — stabilizuje ćelijske membrane i rad srčanog mišića)",
        ],
        "grupe_lekova": [
            "Receptni preparati kalijum-hlorida (KCl) kod hipokalijemije izazvane diureticima (isključivo uz kontrolu kalijuma u serumu)",
            "Korekcija doze diuretika kod kardiologa ili interniste",
        ],
        "napomena": "Suplemente kalijuma u većim dozama ne uzimati bez laboratorijske provere zbog rizika od hiperkalijemije.",
    },
    {
        "id": "koagulacija_tromboza",
        "oblast": "15. Poremećaj koagulacije i rizik od tromboze (povišen D-dimer, Fibrinogen, Trombociti)",
        "kljucni_parametri": ["D-dimer", "Fibrinogen", "Trombociti", "PT", "INR", "aPTT"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["d-dimer", "tromb", "vena", "zgrušav", "zgrusav", "aspirin", "kardiopirin"],
        "suplementi": [
            "Omega-3 masne kiseline (1000–2000 mg) i ekstrakt belog luka / đumbira (blaga podrška mikrocirkulaciji)",
            "Flavonoidi (diosmin + hesperidin 500–1000 mg dnevno) i rutin kod venske insuficijencije",
            "VAŽNO: Ne uvoditi natokinazu, ginko, visoke doze vitamina E ili kurkumina ako već pijete antikoagulanse ili antiagregacione lekove",
        ],
        "grupe_lekova": [
            "Antiagregacioni lekovi (acetilsalicilna kiselina 75–100 mg, klopidogrel) za prevenciju arterijske tromboze",
            "Direktni oralni antikoagulansi — DOAK (rivaroksaban, apiksaban, dabigatran) i niskomolekularni heparini",
        ],
        "napomena": "Povišen D-dimer uz bol/otok potkolenice ili nagli nedostatak daha zahteva hitan lekarski pregled.",
    },
    {
        "id": "hipertenzija_srce",
        "oblast": "16. Kardiovaskularna podrška i povišen krvni pritisak (povišen NT-proBNP, Homocistein, simptomi pritiska)",
        "kljucni_parametri": ["NT-proBNP", "Homocistein", "CK", "LDH"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["pritisak", "hipertenz", "srce", "aritmij", "tahikard"],
        "suplementi": [
            "Koenzim Q10 (100–200 mg dnevno — energetska podrška miokardu)",
            "Magnezijum taurat ili glicinat (300–400 mg dnevno) i Omega-3 masne kiseline (1000–2000 mg)",
            "Ekstrakt ploda i cveta gloga (Crataegus) i L-arginin / L-citrulin za podršku azot-oksidu i elastičnosti krvnih sudova",
        ],
        "grupe_lekova": [
            "Antihipertenzivi: ACE inhibitori, ARB sartani, blokatori kalcijumskih kanala (amlodipin), beta-blokatori i tiazidni diuretici",
        ],
        "napomena": "Suplementi nisu zamena za propisanu antihipertenzivnu terapiju; pritisak meriti ujutru i uveče.",
    },
    {
        "id": "lokomotorni_zglobovi_kicma",
        "oblast": "17. Lokomotorni sistem, diskus hernija, stenoza, išijas i bolovi u zglobovima",
        "kljucni_parametri": ["CRP", "Sedimentacija", "Reumatoidni faktor", "Vitamin D"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["diskus", "hernij", "išijas", "isijas", "stenoz", "kičm", "kicm", "zglob", "kolen", "kuk", "vrat", "lumba"],
        "suplementi": [
            "Neurotropni B-kompleks (B1 benfotiamin, B6, B12 metilkobalamin + uridin-monofosfat) za regeneraciju perifernih nerava kod išijasa i radikulopatije",
            "Hidrolizovani kolagen tip I i II (10 g dnevno) + Hijaluronska kiselina + Vitamin C za hrskavicu i tetive",
            "Glukozamin sulfat (1500 mg) + Hondroitin sulfat (1200 mg) + MSM (1000–2000 mg) + ekstrakt tamjana (Boswellia serrata)",
            "Magnezijum glicinat (350 mg uveče) za opuštanje paravertebralnog spazma muskulature",
        ],
        "grupe_lekova": [
            "Nesteroidni antiinflamatorni lekovi — NSAIL (diklofenak, ibuprofen, meloksikam, etorikoksib — kratkotrajno uz zaštitu želuca)",
            "Miorelaksansi (tolperizon, tizanidin) kod jakog mišićnog spazma i neurotrofni lekovi (pregabalin/gabapentin kod neuropatskog bola)",
        ],
        "napomena": "U Tabu 4 aplikacije dostupan je ciljani program ilustrovanih vežbi za kičmu, stenozu, išijas i zglobove.",
    },
    {
        "id": "pankreas_varenje",
        "oblast": "18. Pankreas i enzimi varenja (povišena Amilaza, Lipaza, nadimanje posle masnih obroka)",
        "kljucni_parametri": ["Amilaza", "Lipaza"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["pankreas", "amilaz", "lipaz", "nadimanj", "varenj"],
        "suplementi": [
            "Digestivni enzimi biljnog porekla (lipaza, amilaza, proteaza) uz glavne obroke kod blage dispepsije",
            "Čaj od kamilice, nane, komorača i đumbira za smirivanje grčeva digestivnog trakta",
            "Probiotici sa više sojeva (Lactobacillus i Bifidobacterium, 10–20 milijardi CFU)",
        ],
        "grupe_lekova": [
            "Pankreatin u gastrorezistentnim kapsulama (10.000–25.000 jedinica lipaze uz obrok kod egzokrine insuficijencije pankreasa)",
        ],
        "napomena": "Jak pojasni bol u gornjem delu stomaka uz skok amilaze/lipaze > 3x zahteva hitan hirurški/internistički pregled.",
    },
    {
        "id": "zeludac_refluks_gastritis",
        "oblast": "19. Želudac, gastritis i refluks — GERB (gorušica, bol u epigastrijumu, Helicobacter pylori)",
        "kljucni_parametri": ["Hemoglobin", "Feritin", "Vitamin B12"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["želud", "zelud", "gastrit", "gorušic", "gorusic", "refluks", "helicobacter", "čir", "cir"],
        "suplementi": [
            "Cink-karnozin (75 mg 2 puta dnevno) i L-glutamin (3–5 g dnevno) za obnovu sluzokože želuca",
            "Deglicirizovani sladić — DGL (400 mg pre obroka) i Mastika (Mastic gum 500–1000 mg dnevno)",
            "Alginati posle obroka za mehaničku barijeru protiv kiseline i probiotik Saccharomyces boulardii",
        ],
        "grupe_lekova": [
            "Inhibitori protonske pumpe — PPI (pantoprazol, omeprazol, esomeprazol) i H2 blokatori (famotidin)",
            "Eradikaciona terapija za Helicobacter pylori (kombinacija PPI, bizmuta i ciljanih antibiotika po preporuci gastroenterologa)",
        ],
        "napomena": "Dugotrajno uzimanje PPI duže od 6–12 meseci zahteva periodičnu proveru vitamina B12, magnezijuma i gvožđa.",
    },
    {
        "id": "prostata_musko_zdravlje",
        "oblast": "20. Zdravlje prostate i muški urogenitalni sistem (povišen PSA, otežano/noćno mokrenje)",
        "kljucni_parametri": ["PSA ukupni", "Slobodni PSA"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["prostat", "psa", "noćno mokrenj", "nocno mokrenj"],
        "suplementi": [
            "Standardizovani ekstrakt testeraste palme — Saw Palmetto (320 mg dnevno, 85–95% masnih kiselina)",
            "Ekstrakt korena koprive (300 mg), beta-sitosterol i ulje semena bundeve",
            "Likopen (10–15 mg dnevno iz kuvanog paradajza ili suplementa), Cink (15 mg) i Selen (100 mcg)",
        ],
        "grupe_lekova": [
            "Alfa-1 blokatori (tamsulozin, doksazosin) za opuštanje glatkih mišića vrata bešike i prostate",
            "Inhibitori 5-alfa reduktaze (finasterid, dutasterid) za smanjenje zapremine uvećane prostate",
        ],
        "napomena": "Svako povišenje PSA zahteva pregled urologa, ultrazvuk prostate i izračunavanje odnosa fPSA/tPSA.",
    },
    {
        "id": "hormoni_zene_pcos_menopauza",
        "oblast": "21. Ženski hormonski balans, PCOS i perimenopauza (FSH, LH, Estradiol, Progesteron, Prolaktin)",
        "kljucni_parametri": ["FSH", "LH", "Estradiol", "Progesteron", "Prolaktin", "Testosteron"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["ciklus", "menstru", "pcos", "menopauz", "valunz", "jajnic", "prolaktin"],
        "suplementi": [
            "Mio-inozitol (2000–4000 mg dnevno) kod sindroma policističnih jajnika (PCOS) i neredovnih ciklusa",
            "Ekstrakt konopljike — Vitex agnus-castus (20–40 mg ujutru) za podršku lutealnoj fazi i ublažavanje PMS-a",
            "Ulje žutog noćurka (GLA) i Vitamin B6 (P-5-P) za hormonsku ravnotežu",
            "Fitoestrogeni (crvena detelina, izoflavoni soje) i žalfija za smanjenje valunga u perimenopauzi",
        ],
        "grupe_lekova": [
            "Ginekološka hormonska terapija (gestageni, kombinovani oralni kontraceptivi ili bioidentična supstituciona terapija u menopauzi)",
            "Dopaminergički agonisti (kabergolin, bromokriptin) kod hiperprolaktinemije po proceni endokrinologa",
        ],
        "napomena": "Polne hormone uvek tumačiti prema tačnom danu menstrualnog ciklusa (folikularna, ovulatorna ili lutealna faza).",
    },
    {
        "id": "stres_san_kortizol",
        "oblast": "22. Hronični stres, nesanica i iscrpljenost (povišen Kortizol, umor, napetost)",
        "kljucni_parametri": ["Kortizol", "Magnezijum", "Glukoza"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["stres", "nesanic", "san", "spavanj", "anksioz", "nervoz", "iscrpljen"],
        "suplementi": [
            "Ašvaganda — KSM-66 ili Sensoril (300–600 mg dnevno — adaptogen koji smanjuje jutarnji/večernji kortizol)",
            "Magnezijum bisglicinat ili L-treonat (300–400 mg 1 sat pre spavanja)",
            "L-teanin (100–200 mg) i ekstrakt matičnjaka, pasiflore ili valerijane za dublji san bez jutarnje pospanosti",
            "Melatonin (0.5–3 mg 30 minuta pre spavanja kod poremećaja cirkadijalnog ritma)",
        ],
        "grupe_lekova": [
            "Kratkotrajna sedativna/anksiolitička terapija ili savremeni antidepresivi (SSRI/SNRI) isključivo po indikaciji psihijatra ili neurologa",
        ],
        "napomena": "Ašvagandu koristiti sa oprezom kod osoba sa hipertireozom ili autoimunim bolestima štitne žlezde.",
    },
    {
        "id": "alergije_histamin_eozinofili",
        "oblast": "23. Alergijske reakcije i histaminska osetljivost (povišeni Eozinofili, Ukupni IgE)",
        "kljucni_parametri": ["Eozinofili", "Ukupni IgE", "Bazofili"],
        "uslov": "visok",
        "simptomi_kljucne_reci": ["alergij", "polen", "svrab", "koprivnjač", "koprivnjac", "kijanj", "sinus"],
        "suplementi": [
            "Kvercetin (500 mg 2 puta dnevno — prirodni stabilizator mastocita koji smanjuje oslobađanje histamina)",
            "Vitamin C (1000 mg dnevno — ubrzava razgradnju histamina) i ekstrakt lista crne ribizle",
            "DAO enzim (diamin-oksidaza pre obroka) kod intolerancije na histamin iz hrane",
            "Ulje crnog kumina (Nigella sativa 1000–2000 mg dnevno) za podršku disajnim putevima u sezoni alergija",
        ],
        "grupe_lekova": [
            "Nesedativni antihistaminici druge generacije (loratadin, desloratadin, cetirizin, levocetirizin, feksofenadin)",
            "Intranazalni kortikosteroidni sprejevi (mometazon, flutikazon) kod alergijskog rinitisa",
        ],
        "napomena": "Izrazito povišeni eozinofili bez očigledne alergije zahtevaju i parazitološku obradu.",
    },
    {
        "id": "mikrobiom_creva_imunitet",
        "oblast": "24. Crevna flora, propustljivost creva i post-antibiotski oporavak",
        "kljucni_parametri": ["Leukociti", "CRP", "Albumin", "Kalprotektin"],
        "uslov": "bilo_koji",
        "simptomi_kljucne_reci": ["crev", "stolic", "proliv", "zatvor", "antibiotik", "kandid", "mikrobiom"],
        "suplementi": [
            "Saccharomyces boulardii (250–500 mg dnevno — otporan na antibiotike, štiti crevnu sluzokožu)",
            "Multi-sojni probiotici (Lactobacillus acidophilus, L. plantarum, Bifidobacterium lactis) + prebiotici (inulin, FOS)",
            "Natrijum-butirat (300–600 mg dnevno — glavno gorivo za regeneraciju ćelija debelog creva) i L-glutamin",
        ],
        "grupe_lekova": [
            "Crevni antiseptici i spazmolitici (mebeverin, trimebutin) kod sindroma nervoznih creva (IBS)",
            "Specifična antiinflamatorna terapija creva (mesalazin) kod dokazanih zapaljenskih bolesti creva",
        ],
        "napomena": "Probiotik uzimati najmanje 2–3 sata odvojeno od doze antibiotika i nastaviti 2–4 nedelje nakon terapije.",
    },
]


def odaberi_relevantne_smernice(
    uneseni_parametri: dict,
    odstupanja: list = None,
    simptomi: str = "",
) -> dict:
    """
    Vraća strukturu za sekciju 'suplementi_i_lekovi' usklađenu sa pronađenim odstupanjima
    i unetim simptomima, plus sve ostale oblasti dostupne na pregled.
    """
    uneseni = uneseni_parametri or {}
    odst_nazivi = set()
    for o in (odstupanja or []):
        if isinstance(o, dict) and o.get("parametar"):
            odst_nazivi.add(str(o["parametar"]).strip())
        elif isinstance(o, str):
            odst_nazivi.add(o.strip())

    simpt_lower = str(simptomi or "").lower()
    izabrane = []
    ostale = []

    for obl in PROSIRENE_SMERNICE_OBLASTI:
        klj_p = set(obl.get("kljucni_parametri", []))
        pogodak_param = bool(klj_p & odst_nazivi)
        pogodak_simpt = any(kw in simpt_lower for kw in obl.get("simptomi_kljucne_reci", []))
        if pogodak_param or pogodak_simpt:
            izabrane.append(obl)
        else:
            ostale.append(obl)

    if not izabrane:
        # Ako nema specifičnih odstupanja, prikazujemo 6 najvažnijih preventivnih oblasti, a ostale su dostupne u katalogu
        izabrane = PROSIRENE_SMERNICE_OBLASTI[:6]
        ostale = PROSIRENE_SMERNICE_OBLASTI[6:]

    return {
        "upozorenje": UPZORENJE_OPSTE,
        "oblasti": izabrane,
        "sve_oblasti": PROSIRENE_SMERNICE_OBLASTI,
        "ostale_oblasti": ostale,
    }
