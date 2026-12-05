import base64
from datetime import datetime, timedelta
import hashlib
import json
import os
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st

PAKETI_PRO = {
    "pojedinacna": {
        "naziv": "Pojedinačna analiza (1 kredit)",
        "cena_rsd": 500,
        "tip": "kredit",
        "krediti": 1,
        "dana": 0,
        "opis": "Jednokratna kompletna analiza i PDF izveštaj (500 RSD).",
    },
    "mesecni": {
        "naziv": "Mesečni pristup (30 dana)",
        "cena_rsd": 2800,
        "tip": "pretplata",
        "krediti": 0,
        "dana": 30,
        "opis": "Aktivan pristup aplikaciji 30 dana od aktivacije (2.800 RSD).",
    },
    "godisnji": {
        "naziv": "Godišnji pristup (365 dana)",
        "cena_rsd": 24000,
        "tip": "pretplata",
        "krediti": 0,
        "dana": 365,
        "opis": "Aktivan pristup aplikaciji 365 dana od aktivacije (24.000 RSD).",
    },
}

LOKALNI_FAJL_NALOGA = "pro_nalozi_baza.json"


def _hash_lozinke(lozinka: str, so: str = "analiza_zdravlja_pro_2026") -> str:
    return hashlib.sha256(f"{so}:{lozinka}".encode("utf-8")).hexdigest()


def _sada() -> datetime:
    return datetime.now()


def _parse_dt(v: Optional[str]) -> Optional[datetime]:
    if not v:
        return None
    try:
        return datetime.fromisoformat(v)
    except Exception:
        return None


def _dohvati_database_url() -> str:
    try:
        if "DATABASE_URL" in st.secrets and str(st.secrets["DATABASE_URL"]).strip():
            return str(st.secrets["DATABASE_URL"]).strip()
    except Exception:
        pass
    return os.environ.get("DATABASE_URL", "").strip()


def _otvori_pg_konekciju(db_url: str):
    if not db_url:
        return None
    try:
        import psycopg
        return psycopg.connect(db_url, autocommit=True)
    except Exception:
        try:
            import psycopg2
            conn = psycopg2.connect(db_url)
            conn.autocommit = True
            return conn
        except Exception:
            return None


def _ucitaj_iz_pg_baze(db_url: str) -> Optional[Dict[str, Any]]:
    conn = _otvori_pg_konekciju(db_url)
    if conn is None:
        return None
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS pro_baza_stanje (
                    id INTEGER PRIMARY KEY,
                    podaci_json TEXT NOT NULL,
                    azurirano TIMESTAMPTZ DEFAULT NOW()
                );
                """
            )
            cur.execute("SELECT podaci_json FROM pro_baza_stanje WHERE id = 1;")
            row = cur.fetchone()
            if row and row[0]:
                ucitano = json.loads(row[0])
                if isinstance(ucitano, dict):
                    return ucitano
        return {"nalozi": {}, "zahtevi_uplata": []}
    except Exception:
        return None
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _upisi_pregled_u_pg_tabelu(
    db_url: str,
    email_ustanove: str,
    pacijent_id: str,
    ime_pacijenta: str,
    pol: str,
    godine: int,
    dijagnoza: str = "",
    nalaz_misljenje: str = "",
    terapija_lekovi: str = "",
    napomena_lekara: str = "",
    parametri: Optional[Dict[str, Any]] = None,
    datum_pregleda: str = "",
) -> bool:
    conn = _otvori_pg_konekciju(db_url)
    if conn is None:
        return False
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS pro_pregledi_pacijenata (
                    id SERIAL PRIMARY KEY,
                    email_ustanove TEXT NOT NULL,
                    pacijent_id TEXT NOT NULL,
                    ime_pacijenta TEXT NOT NULL,
                    pol TEXT,
                    godine INTEGER,
                    dijagnoza TEXT,
                    nalaz_misljenje TEXT,
                    terapija_lekovi TEXT,
                    napomena_lekara TEXT,
                    parametri_json TEXT,
                    datum_pregleda TEXT,
                    kreirano TIMESTAMPTZ DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                INSERT INTO pro_pregledi_pacijenata (
                    email_ustanove, pacijent_id, ime_pacijenta, pol, godine,
                    dijagnoza, nalaz_misljenje, terapija_lekovi, napomena_lekara,
                    parametri_json, datum_pregleda
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
                """,
                (
                    email_ustanove,
                    pacijent_id,
                    ime_pacijenta,
                    pol,
                    int(godine or 0),
                    dijagnoza or "",
                    nalaz_misljenje or "",
                    terapija_lekovi or "",
                    napomena_lekara or "",
                    json.dumps(parametri or {}, ensure_ascii=False),
                    datum_pregleda or _sada().strftime("%d.%m.%Y. %H:%M"),
                ),
            )
        return True
    except Exception:
        return False
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _sacuvaj_u_pg_bazu(db_url: str, baza: Dict[str, Any]) -> bool:
    conn = _otvori_pg_konekciju(db_url)
    if conn is None:
        return False
    try:
        payload = json.dumps(baza, ensure_ascii=False)
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS pro_baza_stanje (
                    id INTEGER PRIMARY KEY,
                    podaci_json TEXT NOT NULL,
                    azurirano TIMESTAMPTZ DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                INSERT INTO pro_baza_stanje (id, podaci_json, azurirano)
                VALUES (1, %s, NOW())
                ON CONFLICT (id) DO UPDATE
                SET podaci_json = EXCLUDED.podaci_json,
                    azurirano = NOW();
                """,
                (payload,),
            )
        return True
    except Exception:
        return False
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _ucitaj_lokalni_json() -> Dict[str, Any]:
    baza: Dict[str, Any] = {"nalozi": {}, "zahtevi_uplata": []}
    if os.path.exists(LOKALNI_FAJL_NALOGA):
        try:
            with open(LOKALNI_FAJL_NALOGA, "r", encoding="utf-8") as f:
                ucitano = json.load(f)
                if isinstance(ucitano, dict):
                    baza["nalozi"] = ucitano.get("nalozi", {})
                    baza["zahtevi_uplata"] = ucitano.get("zahtevi_uplata", [])
                    if "pacijenti_po_nalogu" in ucitano:
                        baza["pacijenti_po_nalogu"] = ucitano.get("pacijenti_po_nalogu", {})
        except Exception:
            pass
    return baza


def _upisi_lokalni_json(baza: Dict[str, Any]) -> None:
    try:
        with open(LOKALNI_FAJL_NALOGA, "w", encoding="utf-8") as f:
            json.dump(baza, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def ucitaj_bazu_naloga() -> Dict[str, Any]:
    if "pro_baza_memorija" not in st.session_state:
        baza: Dict[str, Any] = {"nalozi": {}, "zahtevi_uplata": []}
        db_url = _dohvati_database_url()
        pg_baza = _ucitaj_iz_pg_baze(db_url) if db_url else None
        lokalna_baza = _ucitaj_lokalni_json()

        if isinstance(pg_baza, dict) and (
            pg_baza.get("nalozi")
            or pg_baza.get("zahtevi_uplata")
            or pg_baza.get("pacijenti_po_nalogu")
        ):
            baza["nalozi"] = pg_baza.get("nalozi", {})
            baza["zahtevi_uplata"] = pg_baza.get("zahtevi_uplata", [])
            if "pacijenti_po_nalogu" in pg_baza:
                baza["pacijenti_po_nalogu"] = pg_baza.get("pacijenti_po_nalogu", {})
            _upisi_lokalni_json(baza)
        else:
            baza = lokalna_baza
            if db_url and (
                baza.get("nalozi")
                or baza.get("zahtevi_uplata")
                or baza.get("pacijenti_po_nalogu")
            ):
                _sacuvaj_u_pg_bazu(db_url, baza)

        for em, nal in baza.get("nalozi", {}).items():
            if "status_pristupa" not in nal:
                nal["status_pristupa"] = "approved"
        st.session_state["pro_baza_memorija"] = baza
    return st.session_state["pro_baza_memorija"]


def sacuvaj_bazu_naloga(baza: Dict[str, Any]) -> None:
    st.session_state["pro_baza_memorija"] = baza
    _upisi_lokalni_json(baza)
    db_url = _dohvati_database_url()
    if db_url:
        _sacuvaj_u_pg_bazu(db_url, baza)


def kreiraj_nalog_ustanove(
    email: str,
    lozinka: str,
    naziv_ustanove: str,
    adresa: str = "",
    telefon: str = "",
    status_pristupa: str = "pending",
    napomena: str = "",
) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    naziv_c = (naziv_ustanove or "").strip()
    if not email_c or "@" not in email_c:
        return False, "Unesite ispravnu e-mail adresu ustanove."
    if len((lozinka or "").strip()) < 6:
        return False, "Lozinka mora imati najmanje 6 karaktera."
    if not naziv_c:
        return False, "Unesite naziv laboratorije ili doktorske ordinacije."

    baza = ucitaj_bazu_naloga()
    if email_c in baza["nalozi"]:
        return False, "Nalog sa ovom e-mail adresom već postoji. Prijavite se."

    baza["nalozi"][email_c] = {
        "email": email_c,
        "lozinka_hash": _hash_lozinke(lozinka.strip()),
        "naziv_ustanove": naziv_c,
        "adresa": (adresa or "").strip(),
        "telefon": (telefon or "").strip(),
        "status_pristupa": status_pristupa,  # pending | approved | blocked
        "krediti": 0,
        "pretplata_do": None,
        "paket_naziv": "Čeka odobrenje administratora" if status_pristupa == "pending" else "Bez aktivnog paketa",
        "kreiran": _sada().isoformat(),
        "odobren_datum": _sada().isoformat() if status_pristupa == "approved" else None,
        "ukupno_analiza": 0,
        "napomena": (napomena or "").strip(),
    }
    sacuvaj_bazu_naloga(baza)
    st.session_state["pro_ulogovani_email"] = email_c
    if status_pristupa == "pending":
        return True, "Nalog je kreiran i evidentiran. Čeka odobrenje administratora za pristup analizama."
    return True, "Nalog je uspešno kreiran i prijavljen."


def prijavi_nalog_ustanove(email: str, lozinka: str) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    baza = ucitaj_bazu_naloga()
    nalog = baza["nalozi"].get(email_c)
    if not nalog:
        return False, "Nalog sa tim e-mailom nije pronađen."
    if nalog.get("lozinka_hash") != _hash_lozinke((lozinka or "").strip()):
        return False, "Pogrešna lozinka."

    st.session_state["pro_ulogovani_email"] = email_c
    return True, f"Prijavljeni ste kao: {nalog.get('naziv_ustanove', email_c)}"


def odjavi_nalog_ustanove() -> None:
    st.session_state.pop("pro_ulogovani_email", None)


def dohvati_aktivni_nalog() -> Optional[Dict[str, Any]]:
    email = st.session_state.get("pro_ulogovani_email")
    if not email:
        return None
    baza = ucitaj_bazu_naloga()
    return baza["nalozi"].get(email)


def azuriraj_podatke_ustanove_naloga(email: str, naziv: str, adresa: str, telefon: str) -> None:
    baza = ucitaj_bazu_naloga()
    if email in baza["nalozi"]:
        baza["nalozi"][email]["naziv_ustanove"] = (naziv or "").strip()
        baza["nalozi"][email]["adresa"] = (adresa or "").strip()
        baza["nalozi"][email]["telefon"] = (telefon or "").strip()
        sacuvaj_bazu_naloga(baza)


def promeni_status_pristupa_korisnika(
    email: str,
    novi_status: str,
    napomena: Optional[str] = None,
) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    baza = ucitaj_bazu_naloga()
    nalog = baza["nalozi"].get(email_c)
    if not nalog:
        return False, "Korisnik nije pronađen."
    nalog["status_pristupa"] = novi_status
    if novi_status == "approved":
        nalog["odobren_datum"] = _sada().isoformat()
        if nalog.get("paket_naziv") == "Čeka odobrenje administratora":
            nalog["paket_naziv"] = "Odobren nalog"
    if napomena is not None:
        nalog["napomena"] = napomena.strip()
    sacuvaj_bazu_naloga(baza)
    return True, f"Status naloga {email_c} promenjen u '{novi_status}'."


def obrisi_nalog_korisnika(email: str) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    baza = ucitaj_bazu_naloga()
    if email_c not in baza["nalozi"]:
        return False, "Nalog nije pronađen."
    del baza["nalozi"][email_c]
    baza["zahtevi_uplata"] = [z for z in baza.get("zahtevi_uplata", []) if z.get("email") != email_c]
    if st.session_state.get("pro_ulogovani_email") == email_c:
        st.session_state.pop("pro_ulogovani_email", None)
    sacuvaj_bazu_naloga(baza)
    return True, f"Nalog {email_c} je obrisan iz evidencije."


def status_pristupa_naloga(nalog: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not nalog:
        return {
            "aktivan": False,
            "rezim": "neaktivan",
            "opis": "Niste prijavljeni na nalog laboratorije/ordinacije.",
            "krediti": 0,
            "pretplata_do_str": "-",
        }

    st_pristupa = str(nalog.get("status_pristupa", "approved")).lower()
    if st_pristupa == "pending":
        return {
            "aktivan": False,
            "rezim": "na_cekanju",
            "opis": "Vaš nalog je evidentiran i čeka odobrenje administratora.",
            "krediti": int(nalog.get("krediti", 0) or 0),
            "pretplata_do_str": "-",
        }
    if st_pristupa == "blocked":
        return {
            "aktivan": False,
            "rezim": "blokiran",
            "opis": "Pristup ovom nalogu je blokiran od strane administratora.",
            "krediti": int(nalog.get("krediti", 0) or 0),
            "pretplata_do_str": "-",
        }

    krediti = int(nalog.get("krediti", 0) or 0)
    pretplata_dt = _parse_dt(nalog.get("pretplata_do"))
    sada = _sada()

    if pretplata_dt and pretplata_dt > sada:
        return {
            "aktivan": True,
            "rezim": "pretplata",
            "opis": f"Aktivna pretplata ({nalog.get('paket_naziv', 'Pretplata')}) do {pretplata_dt.strftime('%d.%m.%Y. %H:%M')}",
            "krediti": krediti,
            "pretplata_do_str": pretplata_dt.strftime("%d.%m.%Y."),
        }

    if krediti > 0:
        return {
            "aktivan": True,
            "rezim": "krediti",
            "opis": f"Aktivan pristup preko kredita — preostalo analiza: {krediti}",
            "krediti": krediti,
            "pretplata_do_str": pretplata_dt.strftime("%d.%m.%Y.") if pretplata_dt else "-",
        }

    return {
        "aktivan": False,
        "rezim": "neaktivan",
        "opis": "Nalog je odobren, ali nemate aktivnu pretplatu ni preostale kredite (500 / 2.800 / 24.000 RSD).",
        "krediti": 0,
        "pretplata_do_str": pretplata_dt.strftime("%d.%m.%Y.") if pretplata_dt else "-",
    }


def dodeli_paket_nalogu(email: str, paket_kljuc: str, napomena: Optional[str] = None) -> Tuple[bool, str]:
    if paket_kljuc not in PAKETI_PRO:
        return False, "Nepoznat paket."
    baza = ucitaj_bazu_naloga()
    nalog = baza["nalozi"].get((email or "").strip().lower())
    if not nalog:
        return False, "Nalog nije pronađen."

    paket = PAKETI_PRO[paket_kljuc]
    sada = _sada()
    nalog["status_pristupa"] = "approved"
    if not nalog.get("odobren_datum"):
        nalog["odobren_datum"] = sada.isoformat()
    if napomena is not None and napomena.strip():
        nalog["napomena"] = napomena.strip()

    if paket["tip"] == "kredit":
        nalog["krediti"] = int(nalog.get("krediti", 0) or 0) + int(paket["krediti"])
        if not nalog.get("pretplata_do"):
            nalog["paket_naziv"] = paket["naziv"]
    else:
        trenutni_istek = _parse_dt(nalog.get("pretplata_do"))
        osnova = trenutni_istek if (trenutni_istek and trenutni_istek > sada) else sada
        novi_istek = osnova + timedelta(days=int(paket["dana"]))
        nalog["pretplata_do"] = novi_istek.isoformat()
        nalog["paket_naziv"] = paket["naziv"]

    sacuvaj_bazu_naloga(baza)
    return True, f"Odobren nalog i dodeljen paket '{paket['naziv']}' korisniku {nalog['email']}."


def dodeli_prilagodjeni_pristup(
    email: str,
    novi_status: str = "approved",
    dodaj_kredite: int = 0,
    dana_pretplate: int = 0,
    napomena: Optional[str] = None,
) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    baza = ucitaj_bazu_naloga()
    nalog = baza["nalozi"].get(email_c)
    if not nalog:
        return False, "Nalog nije pronađen."

    sada = _sada()
    nalog["status_pristupa"] = novi_status
    if novi_status == "approved":
        nalog["odobren_datum"] = sada.isoformat()
    if napomena is not None:
        nalog["napomena"] = napomena.strip()

    if dodaj_kredite > 0:
        nalog["krediti"] = int(nalog.get("krediti", 0) or 0) + int(dodaj_kredite)
        nalog["paket_naziv"] = f"Krediti ({nalog['krediti']})"

    if dana_pretplate > 0:
        trenutni_istek = _parse_dt(nalog.get("pretplata_do"))
        osnova = trenutni_istek if (trenutni_istek and trenutni_istek > sada) else sada
        novi_istek = osnova + timedelta(days=int(dana_pretplate))
        nalog["pretplata_do"] = novi_istek.isoformat()
        nalog["paket_naziv"] = f"Odobren pristup ({dana_pretplate} dana)"

    sacuvaj_bazu_naloga(baza)
    return True, f"Ažuriran pristup za nalog {email_c}."


def zabelezi_zahtev_za_uplatu(email: str, paket_kljuc: str, poziv_na_broj: str = "") -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    if paket_kljuc not in PAKETI_PRO:
        return False, "Izaberite validan paket."
    baza = ucitaj_bazu_naloga()
    if email_c not in baza["nalozi"]:
        return False, "Nalog ne postoji."

    paket = PAKETI_PRO[paket_kljuc]
    zahtev = {
        "id": f"ZHT-{int(_sada().timestamp())}",
        "email": email_c,
        "naziv_ustanove": baza["nalozi"][email_c].get("naziv_ustanove", ""),
        "paket_kljuc": paket_kljuc,
        "paket_naziv": paket["naziv"],
        "iznos_rsd": paket["cena_rsd"],
        "poziv_na_broj": (poziv_na_broj or "").strip(),
        "status": "na_cekanju",
        "vreme": _sada().strftime("%d.%m.%Y. %H:%M"),
    }
    baza["zahtevi_uplata"].append(zahtev)
    sacuvaj_bazu_naloga(baza)
    return True, f"Prijavljena uplata za '{paket['naziv']}' ({paket['cena_rsd']} RSD). Šifra zahteva: {zahtev['id']}."


def odobri_zahtev_za_uplatu(zahtev_id: str, napomena: str = "") -> Tuple[bool, str]:
    baza = ucitaj_bazu_naloga()
    zahtevi = baza.get("zahtevi_uplata", [])
    zahtev = next((z for z in zahtevi if z.get("id") == zahtev_id), None)
    if not zahtev:
        return False, "Zahtev za uplatu nije pronađen."

    email_c = (zahtev.get("email") or "").strip().lower()
    paket_kljuc = zahtev.get("paket_kljuc", "")

    if paket_kljuc in PAKETI_PRO:
        ok, msg = dodeli_paket_nalogu(email_c, paket_kljuc, napomena=napomena or None)
        if not ok:
            return False, msg
    else:
        ok, msg = promeni_status_pristupa_korisnika(email_c, "approved", napomena=napomena or None)
        if not ok:
            return False, msg

    zahtev["status"] = "odobreno"
    zahtev["obradjeno_vreme"] = _sada().strftime("%d.%m.%Y. %H:%M")
    if napomena.strip():
        zahtev["napomena"] = napomena.strip()

    sacuvaj_bazu_naloga(baza)
    return True, f"Odobrena uplata {zahtev_id} i aktiviran nalog {email_c}."


def odbij_zahtev_za_uplatu(zahtev_id: str, napomena: str = "") -> Tuple[bool, str]:
    baza = ucitaj_bazu_naloga()
    zahtevi = baza.get("zahtevi_uplata", [])
    zahtev = next((z for z in zahtevi if z.get("id") == zahtev_id), None)
    if not zahtev:
        return False, "Zahtev za uplatu nije pronađen."

    zahtev["status"] = "odbijeno"
    zahtev["obradjeno_vreme"] = _sada().strftime("%d.%m.%Y. %H:%M")
    if napomena.strip():
        zahtev["napomena"] = napomena.strip()

    sacuvaj_bazu_naloga(baza)
    return True, f"Zahtev {zahtev_id} je označen kao odbijen."


def potrosi_jedan_pristup_za_analizu(email: str) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    baza = ucitaj_bazu_naloga()
    nalog = baza["nalozi"].get(email_c)
    if not nalog:
        return False, "Morate biti prijavljeni na nalog ustanove."

    st_pristupa = str(nalog.get("status_pristupa", "approved")).lower()
    if st_pristupa != "approved":
        return False, "Vaš nalog još uvek nije odobren od strane administratora."

    pretplata_dt = _parse_dt(nalog.get("pretplata_do"))
    sada = _sada()

    if pretplata_dt and pretplata_dt > sada:
        nalog["ukupno_analiza"] = int(nalog.get("ukupno_analiza", 0) or 0) + 1
        sacuvaj_bazu_naloga(baza)
        return True, "Analiza pokrenuta u okviru aktivne pretplate."

    krediti = int(nalog.get("krediti", 0) or 0)
    if krediti > 0:
        nalog["krediti"] = krediti - 1
        nalog["ukupno_analiza"] = int(nalog.get("ukupno_analiza", 0) or 0) + 1
        sacuvaj_bazu_naloga(baza)
        return True, f"Iskorišćen 1 kredit (500 RSD). Preostalo kredita: {nalog['krediti']}."

    return False, "Nemate aktivnu pretplatu ni kredite za analizu."




# ---------------------------------------------------------------------------
# NBS IPS QR GENERATOR (500 RSD / 2.800 RSD / 24.000 RSD)
# ---------------------------------------------------------------------------
def _ips_cist_tekst(s: str, max_len: int) -> str:
    repl = {
        "č": "c", "ć": "c", "š": "s", "ž": "z", "đ": "d",
        "Č": "C", "Ć": "C", "Š": "S", "Ž": "Z", "Đ": "D",
    }
    txt = str(s or "")
    for k, v in repl.items():
        txt = txt.replace(k, v)
    txt = txt.replace("|", " ").replace("(", " ").replace(")", " ")
    txt = "".join(ch for ch in txt if ord(ch) < 128)
    txt = " ".join(txt.split()).strip()
    return txt[:max_len]


def napravi_ips_podatke(iznos_rsd: int, naziv_paketa: str, email_ustanove: str = "", poziv_na_broj: str = "") -> dict:
    racun_prikaz = "265-0000006586394-16"
    racun_ips = "265000000658639416"
    primalac_prikaz = "Dragan Ljubisavljević Jagodina"
    primalac_ips = _ips_cist_tekst("DRAGAN LJUBISAVLJEVIC JAGODINA", 70)
    iznos_int = int(iznos_rsd)
    iznos_ips = f"RSD{iznos_int},00"

    oznaka_paketa = {
        500: "1 ANALIZA",
        2800: "MESECNI PRISTUP 30 DANA",
        24000: "GODISNJI PRISTUP 365 DANA",
    }.get(iznos_int, _ips_cist_tekst(naziv_paketa, 25))
    svrha_ips = _ips_cist_tekst(f"ANALIZA ZDRAVLJA PRO - {oznaka_paketa}", 35)

    ro_raw = _ips_cist_tekst(poziv_na_broj or "", 35)
    ro_ips = "".join(ch for ch in ro_raw if ch.isalnum() or ch in ("-", "/"))[:35]

    payload_parts = [
        "K:PR",
        "V:01",
        "C:1",
        f"R:{racun_ips}",
        f"N:{primalac_ips}",
        f"I:{iznos_ips}",
        "SF:289",
        f"S:{svrha_ips}",
    ]
    if ro_ips:
        payload_parts.append(f"RO:{ro_ips}")

    payload = "|".join(payload_parts)
    return {
        "primalac": primalac_prikaz,
        "primalac_ips": primalac_ips,
        "racun": racun_prikaz,
        "racun_ips": racun_ips,
        "iznos_rsd": iznos_int,
        "iznos_formatiran": f"{iznos_int:,} RSD".replace(",", "."),
        "iznos_ips": iznos_ips,
        "sifra_placanja": "289",
        "svrha": svrha_ips,
        "poziv_na_broj": ro_ips or "-",
        "payload": payload,
    }


def generisi_ips_qr_png_bytes(iznos_rsd: int, naziv_paketa: str, email_ustanove: str = "", poziv_na_broj: str = "") -> bytes:
    import io as _io
    import qrcode

    info = napravi_ips_podatke(iznos_rsd, naziv_paketa, email_ustanove, poziv_na_broj)
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=9,
        border=4,
    )
    qr.add_data(info["payload"])
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = _io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def prikazi_pro_nalog_i_pakete_ui() -> Dict[str, Any]:
    st.markdown("### 🏥 ANALIZA ZDRAVLJA PRO — Nalog ustanove i paketi pristupa")

    nalog = dohvati_aktivni_nalog()
    col_auth, col_pkg = st.columns([1.05, 1.35])

    with col_auth:
        if nalog:
            st_oznaka = {
                "pending": "⏳ Na čekanju odobrenja",
                "approved": "✅ Odobren",
                "blocked": "⛔ Blokiran",
            }.get(str(nalog.get("status_pristupa", "pending")), "⏳ Na čekanju")
            st.success(
                f"**Ustanova:** {nalog.get('naziv_ustanove')}\n\n"
                f"**E-mail:** {nalog.get('email')}\n\n"
                f"**Status naloga:** {st_oznaka} | **Urađeno analiza:** {nalog.get('ukupno_analiza', 0)}"
            )
            st_info = status_pristupa_naloga(nalog)
            if st_info["aktivan"]:
                st.info(f"🔓 **Status pristupa:** {st_info['opis']}")
            else:
                st.warning(f"🔒 **Status pristupa:** {st_info['opis']}")

            with st.expander("✏️ Izmeni podatke ustanove za PDF", expanded=False):
                n_naz = st.text_input("Naziv ustanove", value=nalog.get("naziv_ustanove", ""), key="edit_ust_naz")
                n_adr = st.text_input("Adresa", value=nalog.get("adresa", ""), key="edit_ust_adr")
                n_tel = st.text_input("Telefon", value=nalog.get("telefon", ""), key="edit_ust_tel")
                if st.button("Sačuvaj podatke ustanove", key="btn_sacuvaj_ust"):
                    azuriraj_podatke_ustanove_naloga(nalog["email"], n_naz, n_adr, n_tel)
                    st.success("Podaci ustanove su ažurirani.")
                    st.rerun()

            if st.button("🚪 Odjavi se sa naloga", key="btn_pro_logout"):
                odjavi_nalog_ustanove()
                st.rerun()
        else:
            tab_login, tab_reg = st.tabs(["Prijava na nalog", "Kreiraj nalog ustanove"])
            with tab_login:
                l_email = st.text_input("E-mail ustanove", placeholder="ordinacija@primer.rs", key="pro_login_email")
                l_pass = st.text_input("Lozinka", type="password", key="pro_login_pass")
                if st.button("Prijavi se", type="primary", use_container_width=True, key="btn_pro_login"):
                    ok, msg = prijavi_nalog_ustanove(l_email, l_pass)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            with tab_reg:
                r_naziv = st.text_input("Naziv laboratorije / ordinacije*", placeholder="Npr. Poliklinika MedLab", key="pro_reg_naziv")
                r_email = st.text_input("E-mail za nalog*", placeholder="kontakt@medlab.rs", key="pro_reg_email")
                r_pass = st.text_input("Lozinka (min. 6 karaktera)*", type="password", key="pro_reg_pass")
                r_adr = st.text_input("Adresa", placeholder="Ulica i broj, grad", key="pro_reg_adr")
                r_tel = st.text_input("Kontakt telefon", placeholder="035/123-456", key="pro_reg_tel")
                if st.button("Kreiraj nalog", type="primary", use_container_width=True, key="btn_pro_reg"):
                    ok, msg = kreiraj_nalog_ustanove(r_email, r_pass, r_naziv, r_adr, r_tel, status_pristupa="pending")
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    with col_pkg:
        st.markdown("#### 💳 Cenovnik, IPS QR kod i podaci za uplatu")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**1 analiza**\n\n### 500 RSD\n\n1 kredit za 1 kompletnu analizu i PDF.")
        with c2:
            st.markdown("**Mesečni pristup**\n\n### 2.800 RSD\n\nAktivan pristup 30 dana.")
        with c3:
            st.markdown("**Godišnji pristup**\n\n### 24.000 RSD\n\nAktivan pristup 365 dana.")

        izbor_paketa = st.radio(
            "Izaberite iznos / paket koji uplaćujete:",
            options=["pojedinacna", "mesecni", "godisnji"],
            format_func=lambda k: f"{PAKETI_PRO[k]['naziv']} — {PAKETI_PRO[k]['cena_rsd']:,} RSD".replace(",", "."),
            horizontal=True,
            key="pro_paket_sel",
        )
        podrazumevani_email = nalog.get("email", "") if nalog else ""
        poziv_br = st.text_input(
            "Poziv na broj / šifra uplate (opciono):",
            value="",
            placeholder="Npr. 2026-01 ili šifra uplate",
            key="pro_poziv_br",
        )

        paket_obj = PAKETI_PRO[izbor_paketa]
        ips_info = napravi_ips_podatke(
            iznos_rsd=paket_obj["cena_rsd"],
            naziv_paketa=paket_obj["naziv"],
            email_ustanove=podrazumevani_email,
            poziv_na_broj=poziv_br,
        )

        from PIL import Image as _PilImage
        import io as _ioStd

        st.success(f"Izabrani iznos za uplatu: **{ips_info['iznos_formatiran']}** ({paket_obj['naziv']})")

        q_col1, q_col2 = st.columns([1, 1.45])
        with q_col1:
            try:
                qr_png_b = generisi_ips_qr_png_bytes(
                    iznos_rsd=paket_obj["cena_rsd"],
                    naziv_paketa=paket_obj["naziv"],
                    email_ustanove=podrazumevani_email,
                    poziv_na_broj=poziv_br,
                )
                qr_pil_img = _PilImage.open(_ioStd.BytesIO(qr_png_b))
                st.image(
                    qr_pil_img,
                    caption=f"IPS QR kod za {ips_info['iznos_formatiran']} — račun {ips_info['racun']}",
                    width=220,
                )
                st.download_button(
                    label=f"⬇️ Preuzmi IPS QR ({ips_info['iznos_rsd']} RSD)",
                    data=qr_png_b,
                    file_name=f"ips_qr_{ips_info['iznos_rsd']}_rsd.png",
                    mime="image/png",
                    use_container_width=True,
                    key=f"dl_ips_qr_{izbor_paketa}_{ips_info['iznos_rsd']}",
                )
            except Exception as qr_err:
                st.warning(f"Dodajte `qrcode[pil]` u `requirements.txt` za prikaz QR slike ({qr_err}).")

        with q_col2:
            st.markdown(
                f"""
                <div class="product-box">
                    <strong>Podaci za uplatu ({ips_info['iznos_formatiran']})</strong><br/>
                    <span style="font-size:0.9rem;">
                        • <strong>Primalac:</strong> {ips_info['primalac']}<br/>
                        • <strong>Račun primaoca:</strong> <code>{ips_info['racun']}</code><br/>
                        • <strong>Iznos:</strong> <strong>{ips_info['iznos_formatiran']}</strong><br/>
                        • <strong>Šifra plaćanja:</strong> {ips_info['sifra_placanja']}<br/>
                        • <strong>Svrha uplate:</strong> {ips_info['svrha']}<br/>
                        • <strong>Poziv na broj:</strong> <code>{ips_info['poziv_na_broj']}</code>
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.caption("IPS NBS QR tekst:")
            st.code(ips_info["payload"], language="text")

        with st.expander("🔍 Pregled sva 3 IPS QR koda odjednom (500 / 2.800 / 24.000 RSD)", expanded=False):
            t500, t2800, t24000 = st.columns(3)
            for col_t, k_t in [(t500, "pojedinacna"), (t2800, "mesecni"), (t24000, "godisnji")]:
                p_t = PAKETI_PRO[k_t]
                info_t = napravi_ips_podatke(p_t["cena_rsd"], p_t["naziv"], podrazumevani_email, poziv_br)
                with col_t:
                    st.markdown(f"**{info_t['iznos_formatiran']}**")
                    try:
                        b_t = generisi_ips_qr_png_bytes(p_t["cena_rsd"], p_t["naziv"], podrazumevani_email, poziv_br)
                        st.image(_PilImage.open(_ioStd.BytesIO(b_t)), caption=p_t["naziv"], width=165)
                    except Exception:
                        pass
                    st.caption(f"Račun: {info_t['racun']}")
                    st.code(info_t["payload"], language="text")

        st.markdown(
            "**Uputstvo za uplatu:** Skenirajte prikazani IPS QR kod u mBanking aplikaciji ili unesite podatke ručno, "
            "pa kliknite dugme ispod da evidentirate uplatu. Za brzu aktivaciju: **063/252-441** ili **draganipriroda@gmail.com**."
        )
        if nalog:
            if st.button("📩 Evidentiraj uplatu i zatraži aktivaciju paketa", type="primary", use_container_width=True, key="btn_zatrazi_paket"):
                ok, msg = zabelezi_zahtev_za_uplatu(nalog["email"], izbor_paketa, poziv_br)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
        else:
            st.info("Prijavite se ili kreirajte nalog ustanove levo da biste povezali paket sa svojim nalogom.")

    if nalog:
        return {
            "email": nalog.get("email", ""),
            "naziv": nalog.get("naziv_ustanove", ""),
            "adresa": nalog.get("adresa", ""),
            "telefon": nalog.get("telefon", ""),
            "logo_b64": nalog.get("logo_b64", ""),
        }
    return {}


def eksportuj_bazu_json(email_naloga: Optional[str] = None) -> str:
    baza = ucitaj_bazu_naloga()
    email_c = (email_naloga or "").strip().lower()
    if email_c:
        nalog_obj = baza.get("nalozi", {}).get(email_c)
        pac_dict = baza.get("pacijenti_po_nalogu", {}).get(email_c, {})
        zaht_lista = [
            z for z in baza.get("zahtevi_uplata", [])
            if str(z.get("email", "")).strip().lower() == email_c
        ]
        paket_naloga = {
            "tip_izvoza": "nalog_ustanove_i_pacijenti",
            "verzija": "2.0",
            "izvezeno_u": datetime.now().isoformat(timespec="seconds"),
            "email": email_c,
            "nalozi": {email_c: nalog_obj} if nalog_obj else {},
            "pacijenti_po_nalogu": {email_c: pac_dict},
            "zahtevi_uplata": zaht_lista,
        }
        return json.dumps(paket_naloga, ensure_ascii=False, indent=2)

    paket_puni = {
        "tip_izvoza": "kompletna_baza_pro",
        "verzija": "2.0",
        "izvezeno_u": datetime.now().isoformat(timespec="seconds"),
        "nalozi": baza.get("nalozi", {}),
        "pacijenti_po_nalogu": baza.get("pacijenti_po_nalogu", {}),
        "zahtevi_uplata": baza.get("zahtevi_uplata", []),
    }
    return json.dumps(paket_puni, ensure_ascii=False, indent=2)


def _spoji_pacijente_dict(ciljni: Dict[str, Any], dolazni: Dict[str, Any]) -> int:
    br_pac = 0
    for pid, p_novi in (dolazni or {}).items():
        if not isinstance(p_novi, dict):
            continue
        br_pac += 1
        if pid not in ciljni or not isinstance(ciljni[pid], dict):
            ciljni[pid] = p_novi
            continue
        post = ciljni[pid]
        for polje in (
            "ime", "pol", "godine", "visina_cm", "tezina_kg", "simptomi",
            "poslednja_poseta", "poslednja_napomena", "poslednja_dijagnoza",
            "poslednji_nalaz_misljenje", "poslednja_terapija_lekovi",
        ):
            if p_novi.get(polje) not in (None, "", 0, 0.0):
                post[polje] = p_novi[polje]

        # Spoji posete bez duplikata po ID-u
        post.setdefault("posete", [])
        id_pos = {x.get("id") for x in post["posete"] if isinstance(x, dict) and x.get("id")}
        for pos_x in (p_novi.get("posete") or []):
            if not isinstance(pos_x, dict):
                continue
            if not pos_x.get("id") or pos_x.get("id") not in id_pos:
                post["posete"].append(pos_x)
                if pos_x.get("id"):
                    id_pos.add(pos_x.get("id"))
        post["posete"].sort(key=lambda x: x.get("datum", ""), reverse=True)

        # Spoji analize bez duplikata po ID-u
        post.setdefault("analize", [])
        id_an = {x.get("id") for x in post["analize"] if isinstance(x, dict) and x.get("id")}
        for an_x in (p_novi.get("analize") or []):
            if not isinstance(an_x, dict):
                continue
            if not an_x.get("id") or an_x.get("id") not in id_an:
                post["analize"].append(an_x)
                if an_x.get("id"):
                    id_an.add(an_x.get("id"))
        post["analize"].sort(key=lambda x: x.get("datum", ""), reverse=True)
    return br_pac


def importuj_bazu_json(
    sadrzaj_json: str,
    zameni_postojece: bool = False,
    ciljni_email: Optional[str] = None,
) -> Tuple[bool, str]:
    try:
        podaci = json.loads(sadrzaj_json)
    except Exception as e:
        return False, f"Neispravan JSON format: {e}"
    if not isinstance(podaci, dict):
        return False, "JSON fajl nema ispravnu strukturu objekta."

    baza = ucitaj_bazu_naloga()
    baza.setdefault("nalozi", {})
    baza.setdefault("pacijenti_po_nalogu", {})
    baza.setdefault("zahtevi_uplata", [])

    cilj_c = (ciljni_email or "").strip().lower()
    uvoz_nalozi = podaci.get("nalozi", {})
    uvoz_pacijenti = podaci.get("pacijenti_po_nalogu", {})
    uvoz_zahtevi = podaci.get("zahtevi_uplata", [])

    # Podrška i ako neko uveze čist rečnik pacijenata za svoj nalog
    if not uvoz_nalozi and not uvoz_pacijenti and cilj_c:
        if isinstance(podaci.get("pacijenti"), dict):
            uvoz_pacijenti = {cilj_c: podaci["pacijenti"]}
        elif isinstance(podaci.get("nalog"), dict):
            em_k = str(podaci["nalog"].get("email") or cilj_c).strip().lower()
            uvoz_nalozi = {em_k: podaci["nalog"]}

    if cilj_c:
        # Uvoz/oporavak isključivo za ulogovanog lekara / laboratoriju na sopstveni nalog
        nal_iz_fajla = None
        if isinstance(uvoz_nalozi, dict) and uvoz_nalozi:
            nal_iz_fajla = uvoz_nalozi.get(cilj_c) or next(iter(uvoz_nalozi.values()))

        if isinstance(nal_iz_fajla, dict):
            postojeci_nal = baza["nalozi"].get(cilj_c, {})
            spojeni_nal = dict(postojeci_nal)
            for k_f, v_f in nal_iz_fajla.items():
                if k_f not in ("email", "lozinka_hash", "krediti", "pretplata_do", "status_pristupa") or zameni_postojece:
                    spojeni_nal[k_f] = v_f
            spojeni_nal["email"] = cilj_c
            if zameni_postojece and nal_iz_fajla.get("lozinka_hash"):
                spojeni_nal["lozinka_hash"] = nal_iz_fajla["lozinka_hash"]
            if zameni_postojece and "krediti" in nal_iz_fajla:
                spojeni_nal["krediti"] = nal_iz_fajla["krediti"]
            if zameni_postojece and "pretplata_do" in nal_iz_fajla:
                spojeni_nal["pretplata_do"] = nal_iz_fajla["pretplata_do"]
            if zameni_postojece and "status_pristupa" in nal_iz_fajla:
                spojeni_nal["status_pristupa"] = nal_iz_fajla["status_pristupa"]
            baza["nalozi"][cilj_c] = spojeni_nal

        pac_iz_fajla = {}
        if isinstance(uvoz_pacijenti, dict):
            if cilj_c in uvoz_pacijenti and isinstance(uvoz_pacijenti[cilj_c], dict):
                pac_iz_fajla = uvoz_pacijenti[cilj_c]
            else:
                for _, p_map in uvoz_pacijenti.items():
                    if isinstance(p_map, dict):
                        pac_iz_fajla.update(p_map)

        baza["pacijenti_po_nalogu"].setdefault(cilj_c, {})
        if zameni_postojece:
            baza["pacijenti_po_nalogu"][cilj_c] = pac_iz_fajla
            br_p = len(pac_iz_fajla)
        else:
            br_p = _spoji_pacijente_dict(baza["pacijenti_po_nalogu"][cilj_c], pac_iz_fajla)

        sacuvaj_bazu_naloga(baza)
        return True, f"Uspešno učitana baza za nalog {cilj_c}: obrađeno {br_p} pacijenata i pripadajući podaci ustanove."

    if "nalozi" not in podaci and "pacijenti_po_nalogu" not in podaci:
        return False, "JSON fajl nema očekivanu strukturu baze ('nalozi' ili 'pacijenti_po_nalogu')."
    if not isinstance(uvoz_nalozi, dict) or not isinstance(uvoz_zahtevi, list):
        return False, "Podaci u JSON fajlu nisu ispravnog tipa."

    if zameni_postojece:
        baza["nalozi"] = uvoz_nalozi
        baza["pacijenti_po_nalogu"] = uvoz_pacijenti if isinstance(uvoz_pacijenti, dict) else {}
        baza["zahtevi_uplata"] = uvoz_zahtevi
    else:
        for em, nal in uvoz_nalozi.items():
            baza["nalozi"][em] = nal
        if isinstance(uvoz_pacijenti, dict):
            for em_p, p_map in uvoz_pacijenti.items():
                baza["pacijenti_po_nalogu"].setdefault(em_p, {})
                if isinstance(p_map, dict):
                    _spoji_pacijente_dict(baza["pacijenti_po_nalogu"][em_p], p_map)
        postojece_id = {z.get("id") for z in baza.get("zahtevi_uplata", []) if z.get("id")}
        for z in uvoz_zahtevi:
            if not z.get("id") or z.get("id") not in postojece_id:
                baza["zahtevi_uplata"].append(z)

    sacuvaj_bazu_naloga(baza)
    uk_pac_uvezeno = sum(
        len(v) for v in (uvoz_pacijenti or {}).values() if isinstance(v, dict)
    ) if isinstance(uvoz_pacijenti, dict) else 0
    return True, f"Uspešno uvezeno {len(uvoz_nalozi)} naloga, {uk_pac_uvezeno} pacijenata i {len(uvoz_zahtevi)} zahteva za uplate."


def _normalizuj_kljuc_pacijenta(ime: str, pol: str = "", godine: int = 0) -> str:
    ime_c = " ".join((ime or "").strip().lower().split())
    pol_c = (pol or "").strip().lower()
    if ime_c:
        return f"{ime_c}|{pol_c}|{int(godine or 0)}"
    return f"pacijent|{pol_c}|{int(godine or 0)}"


def sacuvaj_logo_naloga(email: str, logo_bytes: Optional[bytes]) -> None:
    email_c = (email or "").strip().lower()
    if not email_c:
        return
    baza = ucitaj_bazu_naloga()
    nalog = baza.get("nalozi", {}).get(email_c)
    if not nalog:
        return
    if logo_bytes:
        nalog["logo_b64"] = base64.b64encode(logo_bytes).decode("ascii")
    sacuvaj_bazu_naloga(baza)


def dohvati_logo_naloga(email: str) -> Optional[bytes]:
    email_c = (email or "").strip().lower()
    if not email_c:
        return None
    baza = ucitaj_bazu_naloga()
    nalog = baza.get("nalozi", {}).get(email_c)
    if not nalog:
        return None
    b64_str = nalog.get("logo_b64")
    if not b64_str:
        return None
    try:
        return base64.b64decode(b64_str.encode("ascii"))
    except Exception:
        return None


def _dohvati_pacijente_naloga_dict(baza: Dict[str, Any], email_c: str) -> Dict[str, Any]:
    baza.setdefault("pacijenti_po_nalogu", {})
    baza["pacijenti_po_nalogu"].setdefault(email_c, {})
    return baza["pacijenti_po_nalogu"][email_c]


def sacuvaj_posetu_i_analizu_pacijentu(
    email: str,
    ime_pacijenta: str,
    pol: str,
    godine: int,
    visina_cm: float = 0.0,
    tezina_kg: float = 0.0,
    simptomi: str = "",
    napomena_lekara: str = "",
    dijagnoza: str = "",
    nalaz_misljenje: str = "",
    terapija_lekovi: str = "",
    parametri: Optional[Dict[str, float]] = None,
    rezultat_analize: Optional[Dict[str, Any]] = None,
    tip_zapisa: str = "analiza_i_pregled",
) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    if not email_c:
        return False, "Nalog ustanove nije aktivan."

    baza = ucitaj_bazu_naloga()
    if email_c not in baza.get("nalozi", {}):
        return False, "Nalog ustanove nije pronađen."

    pac_mapa = _dohvati_pacijente_naloga_dict(baza, email_c)
    ime_c = " ".join((ime_pacijenta or "").strip().split())
    if not ime_c:
        ime_c = f"Pacijent ({pol}, {int(godine or 0)} god.)"

    kljuc = _normalizuj_kljuc_pacijenta(ime_c, pol, int(godine or 0))
    sada_str = _sada().strftime("%d.%m.%Y. %H:%M")

    postojece = pac_mapa.get(kljuc, {
        "id": kljuc,
        "ime": ime_c,
        "pol": pol or "Muškarac",
        "godine": int(godine or 45),
        "visina_cm": float(visina_cm or 0.0),
        "tezina_kg": float(tezina_kg or 0.0),
        "simptomi": (simptomi or "").strip(),
        "poslednja_dijagnoza": (dijagnoza or "").strip(),
        "poslednji_nalaz_misljenje": (nalaz_misljenje or "").strip(),
        "poslednja_terapija_lekovi": (terapija_lekovi or "").strip(),
        "poslednja_napomena": (napomena_lekara or "").strip(),
        "prva_poseta": sada_str,
        "poslednja_poseta": sada_str,
        "posete": [],
        "analize": [],
    })

    postojece["ime"] = ime_c
    postojece["pol"] = pol or postojece.get("pol", "Muškarac")
    postojece["godine"] = int(godine or postojece.get("godine", 45))
    if visina_cm and float(visina_cm) > 0:
        postojece["visina_cm"] = float(visina_cm)
    if tezina_kg and float(tezina_kg) > 0:
        postojece["tezina_kg"] = float(tezina_kg)
    if (simptomi or "").strip():
        postojece["simptomi"] = simptomi.strip()
    if (dijagnoza or "").strip():
        postojece["poslednja_dijagnoza"] = dijagnoza.strip()
    if (nalaz_misljenje or "").strip():
        postojece["poslednji_nalaz_misljenje"] = nalaz_misljenje.strip()
    if (terapija_lekovi or "").strip():
        postojece["poslednja_terapija_lekovi"] = terapija_lekovi.strip()
    if (napomena_lekara or "").strip():
        postojece["poslednja_napomena"] = napomena_lekara.strip()
    postojece["poslednja_poseta"] = sada_str

    poseta_zapis = {
        "datum": sada_str,
        "tip_zapisa": tip_zapisa,
        "simptomi": (simptomi or "").strip(),
        "dijagnoza": (dijagnoza or "").strip(),
        "nalaz_misljenje": (nalaz_misljenje or "").strip(),
        "terapija_lekovi": (terapija_lekovi or "").strip(),
        "napomena_lekara": (napomena_lekara or "").strip(),
        "visina_cm": float(visina_cm or postojece.get("visina_cm", 0.0)),
        "tezina_kg": float(tezina_kg or postojece.get("tezina_kg", 0.0)),
        "broj_parametara": len(parametri or {}),
        "odstupanja_broj": len((rezultat_analize or {}).get("odstupanja", [])),
    }
    postojece.setdefault("posete", []).insert(0, poseta_zapis)

    if parametri or rezultat_analize:
        analiza_zapis = {
            "datum": sada_str,
            "parametri": dict(parametri or {}),
            "odstupanja_broj": len((rezultat_analize or {}).get("odstupanja", [])),
            "datum_kontrole": (rezultat_analize or {}).get("datum_kontrole", "-"),
            "sazetak": str((rezultat_analize or {}).get("ai_tumacenje", ""))[:600],
            "simptomi": (simptomi or "").strip(),
            "dijagnoza": (dijagnoza or "").strip(),
            "nalaz_misljenje": (nalaz_misljenje or "").strip(),
            "terapija_lekovi": (terapija_lekovi or "").strip(),
            "napomena_lekara": (napomena_lekara or "").strip(),
        }
        postojece.setdefault("analize", []).insert(0, analiza_zapis)

    pac_mapa[kljuc] = postojece
    sacuvaj_bazu_naloga(baza)

    db_url = _dohvati_database_url()
    pg_ok = False
    if db_url:
        pg_ok = _upisi_pregled_u_pg_tabelu(
            db_url=db_url,
            email_ustanove=email_c,
            pacijent_id=kljuc,
            ime_pacijenta=ime_c,
            pol=postojece["pol"],
            godine=postojece["godine"],
            dijagnoza=dijagnoza,
            nalaz_misljenje=nalaz_misljenje,
            terapija_lekovi=terapija_lekovi,
            napomena_lekara=napomena_lekara,
            parametri=parametri,
            datum_pregleda=sada_str,
        )

    odrediste = "lokalni JSON i eksternu PostgreSQL bazu" if pg_ok else "lokalni JSON fajl"
    return True, f"Karton pacijenta '{ime_c}' je uspešno sačuvan u {odrediste}."


def pretrazi_pacijente_naloga(email: str, upit: str = "") -> List[Dict[str, Any]]:
    email_c = (email or "").strip().lower()
    if not email_c:
        return []
    baza = ucitaj_bazu_naloga()
    pac_mapa = _dohvati_pacijente_naloga_dict(baza, email_c)
    upit_c = (upit or "").strip().lower()
    rezultati = []
    for p in pac_mapa.values():
        if not isinstance(p, dict):
            continue
        if upit_c:
            hay = (
                f"{p.get('ime', '')} {p.get('pol', '')} {p.get('godine', '')} "
                f"{p.get('simptomi', '')} {p.get('poslednja_dijagnoza', '')} "
                f"{p.get('poslednji_nalaz_misljenje', '')} {p.get('poslednja_terapija_lekovi', '')} "
                f"{p.get('poslednja_napomena', '')}"
            ).lower()
            if upit_c not in hay:
                continue
        rezultati.append(p)
    rezultati.sort(key=lambda x: str(x.get("poslednja_poseta", "")), reverse=True)
    return rezultati


def dohvati_pacijenta_naloga(email: str, pacijent_id: str) -> Optional[Dict[str, Any]]:
    email_c = (email or "").strip().lower()
    if not email_c or not pacijent_id:
        return None
    baza = ucitaj_bazu_naloga()
    pac_mapa = _dohvati_pacijente_naloga_dict(baza, email_c)
    return pac_mapa.get(pacijent_id)
