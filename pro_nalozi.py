from datetime import datetime, timedelta
import hashlib
import json
import os
from typing import Any, Dict, Optional, Tuple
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


def ucitaj_bazu_naloga() -> Dict[str, Any]:
    if "pro_baza_memorija" not in st.session_state:
        baza: Dict[str, Any] = {"nalozi": {}, "zahtevi_uplata": []}
        if os.path.exists(LOKALNI_FAJL_NALOGA):
            try:
                with open(LOKALNI_FAJL_NALOGA, "r", encoding="utf-8") as f:
                    ucitano = json.load(f)
                    if isinstance(ucitano, dict):
                        baza["nalozi"] = ucitano.get("nalozi", {})
                        baza["zahtevi_uplata"] = ucitano.get("zahtevi_uplata", [])
            except Exception:
                pass
        st.session_state["pro_baza_memorija"] = baza
    return st.session_state["pro_baza_memorija"]


def sacuvaj_bazu_naloga(baza: Dict[str, Any]) -> None:
    st.session_state["pro_baza_memorija"] = baza
    try:
        with open(LOKALNI_FAJL_NALOGA, "w", encoding="utf-8") as f:
            json.dump(baza, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def kreiraj_nalog_ustanove(
    email: str,
    lozinka: str,
    naziv_ustanove: str,
    adresa: str = "",
    telefon: str = "",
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
        "krediti": 0,
        "pretplata_do": None,
        "paket_naziv": "Bez aktivnog paketa",
        "kreiran": _sada().isoformat(),
        "ukupno_analiza": 0,
    }
    sacuvaj_bazu_naloga(baza)
    st.session_state["pro_ulogovani_email"] = email_c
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


def status_pristupa_naloga(nalog: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not nalog:
        return {
            "aktivan": False,
            "rezim": "neaktivan",
            "opis": "Niste prijavljeni na nalog laboratorije/ordinacije.",
            "krediti": 0,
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
        "opis": "Nemate aktivnu pretplatu ni preostale kredite. Izaberite paket (500 / 2.800 / 24.000 RSD).",
        "krediti": 0,
        "pretplata_do_str": pretplata_dt.strftime("%d.%m.%Y.") if pretplata_dt else "-",
    }


def dodeli_paket_nalogu(email: str, paket_kljuc: str) -> Tuple[bool, str]:
    if paket_kljuc not in PAKETI_PRO:
        return False, "Nepoznat paket."
    baza = ucitaj_bazu_naloga()
    nalog = baza["nalozi"].get((email or "").strip().lower())
    if not nalog:
        return False, "Nalog nije pronađen."

    paket = PAKETI_PRO[paket_kljuc]
    sada = _sada()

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
    return True, f"Dodeljen paket '{paket['naziv']}' nalogu {nalog['email']}."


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


def potrosi_jedan_pristup_za_analizu(email: str) -> Tuple[bool, str]:
    email_c = (email or "").strip().lower()
    baza = ucitaj_bazu_naloga()
    nalog = baza["nalozi"].get(email_c)
    if not nalog:
        return False, "Morate biti prijavljeni na nalog ustanove."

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


def prikazi_pro_nalog_i_pakete_ui() -> Dict[str, Any]:
    st.markdown("### 🏥 ANALIZA ZDRAVLJA PRO — Nalog ustanove i paketi pristupa")

    nalog = dohvati_aktivni_nalog()
    col_auth, col_pkg = st.columns([1.05, 1.35])

    with col_auth:
        if nalog:
            st.success(
                f"**Ustanova:** {nalog.get('naziv_ustanove')}\n\n"
                f"**E-mail:** {nalog.get('email')}\n\n"
                f"**Ukupno urađenih analiza:** {nalog.get('ukupno_analiza', 0)}"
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
                    ok, msg = kreiraj_nalog_ustanove(r_email, r_pass, r_naziv, r_adr, r_tel)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    with col_pkg:
        st.markdown("#### 💳 Cenovnik i kupovina pristupa")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**1 analiza**\n\n### 500 RSD\n\n1 kredit za 1 kompletnu analizu i PDF.")
        with c2:
            st.markdown("**Mesečni pristup**\n\n### 2.800 RSD\n\nAktivan pristup 30 dana.")
        with c3:
            st.markdown("**Godišnji pristup**\n\n### 24.000 RSD\n\nAktivan pristup 365 dana.")

        if nalog:
            izbor_paketa = st.selectbox(
                "Izaberite paket za kupovinu / dopunu:",
                options=["pojedinacna", "mesecni", "godisnji"],
                format_func=lambda k: f"{PAKETI_PRO[k]['naziv']} — {PAKETI_PRO[k]['cena_rsd']:,} RSD".replace(",", "."),
                key="pro_paket_sel",
            )
            poziv_br = st.text_input(
                "Svrha / poziv na broj uplate (opciono):",
                placeholder=f"Npr. {nalog.get('email')}",
                key="pro_poziv_br",
            )
            if os.path.exists("ips_qr.png"):
                st.image("ips_qr.png", caption="IPS QR kod za uplatu (primalac: Dragan Ljubisavljević, račun: 265-0000000658639-41)", width=190)

            st.caption("Nakon uplate iznosa izabranog paketa kliknite ispod da evidentirate uplatu (ili kontaktirajte 063/252-441 / draganipriroda@gmail.com za brzu aktivaciju).")
            if st.button("📩 Evidentiraj uplatu i zatraži aktivaciju paketa", type="primary", use_container_width=True, key="btn_zatrazi_paket"):
                ok, msg = zabelezi_zahtev_za_uplatu(nalog["email"], izbor_paketa, poziv_br)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
        else:
            st.info("Prijavite se ili kreirajte nalog ustanove levo da biste povezali paket sa svojim nalogom.")

    admin_pin_tajna = ""
    try:
        admin_pin_tajna = str(st.secrets.get("PRO_ADMIN_PIN", "") or "")
    except Exception:
        admin_pin_tajna = ""

    if admin_pin_tajna:
        with st.expander("🛠️ Admin aktivacija naloga i paketa (vlasnik sistema)", expanded=False):
            pin_unos = st.text_input("Admin PIN", type="password", key="pro_admin_pin_input")
            if pin_unos == admin_pin_tajna:
                baza = ucitaj_bazu_naloga()
                if baza["zahtevi_uplata"]:
                    st.markdown("**Zahtevi za aktivaciju:**")
                    for idx_z, z in enumerate(baza["zahtevi_uplata"]):
                        if z.get("status") == "na_cekanju":
                            c_a1, c_a2 = st.columns([3, 1])
                            with c_a1:
                                st.write(f"`{z['id']}` | **{z['email']}** ({z['naziv_ustanove']}) -> **{z['paket_naziv']}** ({z['iznos_rsd']} RSD) [{z['vreme']}]")
                            with c_a2:
                                if st.button("Odobri", key=f"odobri_z_{idx_z}"):
                                    ok_d, msg_d = dodeli_paket_nalogu(z["email"], z["paket_kljuc"])
                                    z["status"] = "odobreno" if ok_d else "greska"
                                    sacuvaj_bazu_naloga(baza)
                                    st.success(msg_d)
                                    st.rerun()
                else:
                    st.caption("Trenutno nema zahteva na čekanju.")

                st.markdown("**Ručna dodela paketa bilo kom nalogu:**")
                svi_mailovi = sorted(list(baza["nalozi"].keys()))
                if svi_mailovi:
                    m_sel = st.selectbox("Nalog ustanove", svi_mailovi, key="adm_mail_sel")
                    p_sel = st.selectbox("Paket", ["pojedinacna", "mesecni", "godisnji"], format_func=lambda k: PAKETI_PRO[k]["naziv"], key="adm_pak_sel")
                    if st.button("Dodeli paket odmah", key="btn_adm_dodeli"):
                        ok_d, msg_d = dodeli_paket_nalogu(m_sel, p_sel)
                        st.success(msg_d) if ok_d else st.error(msg_d)
                        st.rerun()

    if nalog:
        return {
            "email": nalog.get("email", ""),
            "naziv": nalog.get("naziv_ustanove", ""),
            "adresa": nalog.get("adresa", ""),
            "telefon": nalog.get("telefon", ""),
        }
    return {}
