import ast
import os
import zipfile

with open("app.py", "r", encoding="utf-8") as f:
    app_src = f.read()

with open("pro_nalozi.py", "r", encoding="utf-8") as f:
    pro_src = f.read()

has_engine = os.path.exists("analiza_engine.py")
print("Has analiza_engine.py:", has_engine)
if has_engine:
    with open("analiza_engine.py", "r", encoding="utf-8") as f:
        eng_src = f.read()
    for line in eng_src.splitlines():
        if "def generisi_pdf_izvestaj" in line or "def " in line and "pdf" in line.lower():
            print("Engine line:", line)

# Dodajemo helper u app.py koji gradi urednu HTML/PDF tabelu sa referentnim vrednostima i crvenim isticanjem odstupanja
# i osiguravamo da `generisi_pdf_izvestaj` dobije i pregled parametara / tabelu sa referentnim vrednostima i odstupanjima.

helper_code = '''

def _pripremi_tabelu_parametara_za_pdf(uneseni_params: dict, rezultat_dict: dict) -> list:
    redovi = []
    for p_naziv, p_val in (uneseni_params or {}).items():
        lis_info = dohvati_lis_opseg(p_naziv)
        ref_str = formatiraj_ref_tekst(p_naziv).replace("Ref: ", "")
        jed_str = lis_info[2] if lis_info and len(lis_info) > 2 else ""
        status_str = oceni_lis_vrednost(p_naziv, p_val)
        je_odstupanje = bool(status_str and status_str != "U referentnom opsegu")
        redovi.append({
            "parametar": p_naziv,
            "vrednost": f"{float(p_val):.2f}".rstrip("0").rstrip("."),
            "referentni_opseg": ref_str,
            "jedinica": jed_str,
            "status": status_str,
            "odstupanje": je_odstupanje,
        })
    return redovi


def _generisi_html_pdf_izvestaj(
    ime_pacijenta: str,
    pol: str,
    godine: int,
    rezultat_analize: dict,
    tabela_parametara: list,
    simptomi: str = "",
    visina_cm=None,
    tezina_kg=None,
    podaci_ustanove: dict = None,
    napomena_lekara: str = "",
) -> str:
    ust = podaci_ustanove or {}
    naziv_u = (ust.get("naziv") or "ANALIZA ZDRAVLJA PRO").strip()
    adresa_u = (ust.get("adresa") or "").strip()
    tel_u = (ust.get("telefon") or "").strip()
    logo_bytes = ust.get("logo_bytes")

    logo_html = ""
    if logo_bytes:
        import base64 as _b64
        b64_img = _b64.b64encode(logo_bytes).decode("ascii")
        logo_html = f'<img src="data:image/png;base64,{b64_img}" style="max-height:64px; max-width:160px; object-fit:contain;" />'

    kontakt_linije = [x for x in [adresa_u, f"Tel: {tel_u}" if tel_u else ""] if x]
    kontakt_html = " &nbsp;|&nbsp; ".join(kontakt_linije)

    pac_linije = [
        f"<strong>Pacijent:</strong> {ime_pacijenta or 'Nije navedeno'}",
        f"<strong>Pol:</strong> {pol}",
        f"<strong>Godine:</strong> {godine}",
    ]
    if visina_cm:
        pac_linije.append(f"<strong>Visina:</strong> {visina_cm} cm")
    if tezina_kg:
        pac_linije.append(f"<strong>Težina:</strong> {tezina_kg} kg")

    redovi_html = []
    for r in tabela_parametara or []:
        if r.get("odstupanje"):
            tr_style = 'background-color:#FDECEA; color:#B71C1C; font-weight:700;'
            badge = f'<span style="display:inline-block; padding:2px 7px; border-radius:4px; background:#C62828; color:#FFFFFF; font-size:11px; font-weight:700;">{r.get("status")}</span>'
        else:
            tr_style = 'background-color:#FFFFFF; color:#1F2937;'
            badge = f'<span style="display:inline-block; padding:2px 7px; border-radius:4px; background:#E8F5E9; color:#1B5E20; font-size:11px; font-weight:600;">{r.get("status") or "U referentnom opsegu"}</span>'

        redovi_html.append(
            f'<tr style="{tr_style}">'
            f'<td style="padding:7px 9px; border:1px solid #D1D5DB;">{r.get("parametar")}</td>'
            f'<td style="padding:7px 9px; border:1px solid #D1D5DB; text-align:right;">{r.get("vrednost")}</td>'
            f'<td style="padding:7px 9px; border:1px solid #D1D5DB;">{r.get("referentni_opseg")}</td>'
            f'<td style="padding:7px 9px; border:1px solid #D1D5DB;">{r.get("jedinica")}</td>'
            f'<td style="padding:7px 9px; border:1px solid #D1D5DB; text-align:center;">{badge}</td>'
            f'</tr>'
        )

    if not redovi_html:
        redovi_html.append(
            '<tr><td colspan="5" style="padding:10px; border:1px solid #D1D5DB; text-align:center;">Nema unetih parametara.</td></tr>'
        )

    napomena_html = ""
    if (napomena_lekara or "").strip():
        napomena_html = f"""
        <div style="margin-top:14px; padding:10px 12px; border-left:4px solid #1B5E20; background:#F1F8E9; border-radius:4px;">
            <div style="font-weight:700; color:#1B5E20; margin-bottom:4px;">Napomena lekara / laboranta:</div>
            <div style="white-space:pre-line; font-size:12px;">{napomena_lekara.strip()}</div>
        </div>
        """

    tumacenje_txt = str((rezultat_analize or {}).get("ai_tumacenje", "")).strip()
    tumacenje_html = ""
    if tumacenje_txt:
        tumacenje_html = f"""
        <div style="margin-top:14px; padding:10px 12px; border:1px solid #E5E7EB; background:#F9FAFB; border-radius:6px;">
            <div style="font-weight:700; color:#111827; margin-bottom:4px;">Stručni rezime i preporuke:</div>
            <div style="white-space:pre-line; font-size:12px; color:#374151;">{tumacenje_txt}</div>
        </div>
        """

    datum_str = datetime.now().strftime("%d.%m.%Y. %H:%M")
    return f"""<!DOCTYPE html>
<html lang="sr">
<head>
<meta charset="utf-8" />
<style>
  body {{ font-family: DejaVu Sans, Arial, sans-serif; color: #111827; font-size: 12px; margin: 24px; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #1B5E20; padding-bottom: 10px; margin-bottom: 14px; }}
  .title {{ font-size: 18px; font-weight: 700; color: #1B5E20; margin: 0; }}
  .meta {{ font-size: 11px; color: #4B5563; margin-top: 3px; }}
  .pac-box {{ background: #F3F4F6; padding: 8px 12px; border-radius: 6px; margin-bottom: 14px; font-size: 12px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 6px; font-size: 12px; }}
  th {{ background: #1B5E20; color: #FFFFFF; padding: 8px 9px; border: 1px solid #1B5E20; text-align: left; }}
  th.num, th.st {{ text-align: center; }}
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">{naziv_u}</div>
      {f'<div class="meta">{kontakt_html}</div>' if kontakt_html else ''}
      <div class="meta">Izveštaj kreiran: {datum_str}</div>
    </div>
    <div>{logo_html}</div>
  </div>
  <div class="pac-box">
    <div>{" &nbsp;|&nbsp; ".join(pac_linije)}</div>
    {f'<div style="margin-top:5px;"><strong>Tegobe / terapija:</strong> {simptomi}</div>' if (simptomi or "").strip() else ''}
  </div>
  <h3 style="margin:0 0 6px 0; color:#111827; font-size:14px;">Laboratorijski parametri i referentne vrednosti</h3>
  <table>
    <thead>
      <tr>
        <th>Parametar</th>
        <th class="num">Vrednost</th>
        <th>Referentni opseg</th>
        <th>Jedinica</th>
        <th class="st">Status</th>
      </tr>
    </thead>
    <tbody>
      {"".join(redovi_html)}
    </tbody>
  </table>
  {napomena_html}
  {tumacenje_html}
</body>
</html>"""
'''

if "def _pripremi_tabelu_parametara_za_pdf" not in app_src:
    target_anchor = "def stilizuj_red_odstupanja(row):"
    assert target_anchor in app_src
    app_src = app_src.replace(target_anchor, helper_code + "\n\n" + target_anchor, 1)

# Proširujemo poziv i generisanje PDF-a u app.py tako da uvek ima lepu tabelu sa referentnim vrednostima i crveno označenim odstupanjima
old_pdf_call = '''            pdf_bytes = generisi_pdf_izvestaj(
                ime_pacijenta=ime_korisnika,
                pol=pol,
                godine=int(godine),
                rezultat_analize=rezultat,
                simptomi=simptomi,
                lekovi=simptomi,
                visina_cm=float(visina_cm) if visina_cm else None,
                tezina_kg=float(tezina_kg) if tezina_kg else None,
                kvalitativni_urin=st.session_state.get("ocr_kvalitativni_urin"),
                podaci_ustanove=podaci_ustanove_pdf,
                napomena_lekara=napomena_lekara,
            )'''

new_pdf_call = '''            _tabela_pdf = _pripremi_tabelu_parametara_za_pdf(uneseni_parametri, rezultat)
            _rezultat_za_pdf = dict(rezultat or {})
            _rezultat_za_pdf["tabela_parametara"] = _tabela_pdf
            try:
                pdf_bytes = generisi_pdf_izvestaj(
                    ime_pacijenta=ime_korisnika,
                    pol=pol,
                    godine=int(godine),
                    rezultat_analize=_rezultat_za_pdf,
                    simptomi=simptomi,
                    lekovi=simptomi,
                    visina_cm=float(visina_cm) if visina_cm else None,
                    tezina_kg=float(tezina_kg) if tezina_kg else None,
                    kvalitativni_urin=st.session_state.get("ocr_kvalitativni_urin"),
                    podaci_ustanove=podaci_ustanove_pdf,
                    napomena_lekara=napomena_lekara,
                )
            except TypeError:
                pdf_bytes = generisi_pdf_izvestaj(
                    ime_pacijenta=ime_korisnika,
                    pol=pol,
                    godine=int(godine),
                    rezultat_analize=_rezultat_za_pdf,
                    simptomi=simptomi,
                    lekovi=simptomi,
                    visina_cm=float(visina_cm) if visina_cm else None,
                    tezina_kg=float(tezina_kg) if tezina_kg else None,
                    podaci_ustanove=podaci_ustanove_pdf,
                    napomena_lekara=napomena_lekara,
                )
            if not pdf_bytes:
                _html_izv = _generisi_html_pdf_izvestaj(
                    ime_pacijenta=ime_korisnika,
                    pol=pol,
                    godine=int(godine),
                    rezultat_analize=_rezultat_za_pdf,
                    tabela_parametara=_tabela_pdf,
                    simptomi=simptomi,
                    visina_cm=float(visina_cm) if visina_cm else None,
                    tezina_kg=float(tezina_kg) if tezina_kg else None,
                    podaci_ustanove=podaci_ustanove_pdf,
                    napomena_lekara=napomena_lekara,
                )
                pdf_bytes = _html_izv.encode("utf-8")'''

assert old_pdf_call in app_src
app_src = app_src.replace(old_pdf_call, new_pdf_call, 1)

ast.parse(app_src)
with open("app.py", "w", encoding="utf-8") as f:
    f.write(app_src)

with zipfile.ZipFile("analiza-zdravlja-pro-v7.zip", "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write("app.py")
    zf.write("pro_nalozi.py")

print("Uspešno dodata tabela sa referentnim vrednostima i crvenim isticanjem odstupanja za PDF izveštaj.")
