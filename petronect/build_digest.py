"""E-mail-resumo diário de aprovação — Li Marcitao.
Uso: python3 build_digest.py data.json out.html out.txt        -> português (Marcio Vianna)
     python3 build_digest.py data.json out.html out.txt en     -> inglês, com objeto e resumo também em chinês (Li Kewei)
     A versão en usa "date" ("DD/MM/AAAA") e, em cada opp, "en" e "zh" = {"title", "summary", "view"}. Imprime o assunto."""
import json, html, sys

NAVY, ORANGE, INK, MUTED, LINE, TILE, BG, AMBER = "#0B2545", "#E8711A", "#1F2A37", "#5A6B7F", "#E2E8F0", "#EEF2F7", "#F3F5F8", "#FFF4E8"
FONT = "Inter,'Segoe UI',Helvetica,Arial,sans-serif"
e = html.escape
FIT = {"alta": ("#E7F6EC", "#1E7B3C", "ADERÊNCIA ALTA"), "média": ("#FFF4E8", "#B45309", "ADERÊNCIA MÉDIA")}


TIPO = {"servico": "Serviço", "produto": "Produto", "ambos": "Serviço + Produto"}
AMB = {"onshore": "Onshore", "offshore": "Offshore", "ambos": "Onshore + Offshore"}
CADEIA = {"upstream": "Upstream", "midstream": "Midstream", "downstream": "Downstream"}
TIME = {"servico": "Lista: Marketing", "produto": "Lista: Trade", "ambos": "Lista: Marketing + Trade"}


# textos por idioma (en leva o chinês junto: é a versão do Li Kewei)
PT = {"how": 'Aprove no Centro ou <b>responda este e-mail</b>, por exemplo: <i>aprovo 1 e 3, recuso 2</i> (ou <i>aprovo todas</i>). Aprovadores: <b>Marcio Vianna ou Li Kewei</b>; vale a primeira decisão e o nome de quem aprovou vai no e-mail aos times. As aprovadas entram no pipeline de Contratos e Oportunidades de Negócios como <b>Nova</b>. As listas diárias vão para o Marketing (serviços) e o Trade (produtos); quem clicar <b>Interested</b> recebe os documentos técnicos e a PPU.',
      "btn": "Aprovar ou recusar", "view": "Visão Hilong:", "due": "Prazo da proposta:", "role": "Inteligência de mercado e licitações &middot; trabalha para Li Kewei e Marcio Vianna &middot; Hilong Brazil", "html": "pt-BR",
      "how_t": "Ou responda este e-mail, por exemplo: aprovo 1 e 3, recuso 2 (ou: aprovo todas). Aprovadores: Marcio Vianna ou Li Kewei; vale a primeira decisão.", "url_t": "Aprovar ou recusar no Centro: ", "fit_t": "aderência"}
EN = {"how": 'Approve in the Operations Center or <b>reply to this email</b>, for example: <i>approve 1 and 3, reject 2</i> (or <i>approve all</i>). Approvers: <b>Marcio Vianna or Li Kewei</b>; the first decision counts and the approver&rsquo;s name goes in the email to the teams.<br>请在运营中心审批，或<b>直接回复本邮件</b>，例如：<i>批准 1 和 3，拒绝 2</i>（或 <i>全部批准</i>）。审批人：Marcio Vianna 或 Li Kewei，以首个决定为准；发给团队的邮件将注明批准人。',
      "btn": "Approve or reject", "view": "Hilong view:", "due": "Proposal deadline · 投标截止:", "role": "Market &amp; Tender Intelligence &middot; works for Li Kewei and Marcio Vianna &middot; Hilong Brazil", "html": "en",
      "how_t": "Or reply to this email, for example: approve 1 and 3, reject 2 (or: approve all) / 或直接回复：批准 1 和 3，拒绝 2（或：全部批准）. Approvers: Marcio Vianna or Li Kewei; the first decision counts.", "url_t": "Approve or reject in the Operations Center: ", "fit_t": "fit"}
X = PT
LINE_EN = {"OCTG e hastes": "OCTG and rods", "Drill pipe / landing string": "Drill pipe / landing string", "Completação": "Completion", "Ferramentas de poço": "Downhole tools",
           "Cabeça de poço e válvulas": "Wellhead and valves", "Elevação artificial": "Artificial lift", "Serviços de sonda": "Rig services", "Fluidos e serviços de poço": "Fluids and well services",
           "Facilities": "Facilities", "Dutos": "Pipelines", "Submarino": "Subsea", "Serviços offshore": "Offshore services", "Sísmica e geofísica": "Seismic and geophysics",
           "Refino e downstream": "Refining and downstream", "Embarcações": "Vessels", "EPC de plataforma": "Platform EPC"}


def to_en(d):
    """Mesmo resumo, em inglês com objeto e resumo também em chinês."""
    global X, FIT, TIPO, TIME
    X = EN
    FIT = {"alta": FIT["alta"][:2] + ("HIGH FIT",), "média": FIT["média"][:2] + ("MEDIUM FIT",)}
    TIPO = {"servico": "Service", "produto": "Product", "ambos": "Service + Product"}
    TIME = {k: v.replace("Lista", "List") for k, v in TIME.items()}
    n, dt = len(d["opps"]), d["date"]
    h = f"{n} {'opportunity' if n == 1 else 'opportunities'} for approval"
    d = dict(d, subject=f"Petronect · {h} · {dt[:5]}", headline=h, preheader=h + " · Marcio Vianna or Li Kewei",
             tagline=f"Petronect screening of {dt} · sorted by proposal deadline · 待审批商机 {n} 个", note=d.get("note_en", ""))
    d["opps"] = [dict(o, title=o["en"]["title"], summary=o["en"]["summary"], view=o["en"]["view"], title2=o["zh"]["title"], summary2=o["zh"]["summary"],
                      line=LINE_EN.get(o["line"], o["line"]), deadline=o["deadline"].replace(" às ", " ")) for o in d["opps"]]
    return d


def ppu_tag(o):
    if X is EN:
        return "PPU: yes (mandatory)" if o.get("ppu") else "No PPU: price directly in Petronect"
    return "PPU: sim (obrigatória)" if o.get("ppu") else "Sem PPU: preço direto na Petronect"


def tags(o):
    """Etiquetas: tipo, ambiente e PPU (PPU obrigatória; sem PPU, preço direto na Petronect)."""
    v = [CADEIA.get(o.get("cadeia")), TIPO.get(o.get("tipo")), AMB.get(o.get("ambiente")), TIME.get(o.get("tipo"))]
    if "ppu" in o:
        v.append(ppu_tag(o))
    v = [x for x in v if x]
    if not v:
        return ""
    return (f'<div style="padding-top:6px;">' + "".join(
        f'<span style="display:inline-block;border:1px solid {LINE};border-radius:12px;padding:2px 9px;margin:0 6px 4px 0;font-family:{FONT};font-size:11px;font-weight:600;color:{NAVY};">{e(x)}</span>'
        for x in v) + '</div>')


def badge(o):
    if not o.get("n"):
        return ""
    col = ORANGE if o.get("fit") == "alta" else "#F2B263"
    return (f'<span style="display:inline-block;background:{col};color:#FFFFFF;border-radius:10px;min-width:18px;'
            f'padding:2px 6px;text-align:center;font-size:11px;font-weight:700;margin-right:8px;">{e(str(o["n"]))}</span>')


def map_block(d):
    if not d.get("map_url"):
        return ""
    return (f'<tr><td style="padding:20px 32px 0 32px;"><img src="{e(d["map_url"])}" width="536" '
            f'alt="{e(d.get("map_alt", "Mapa dos locais de entrega"))}" '
            f'style="display:block;width:100%;max-width:536px;height:auto;border:1px solid {LINE};border-radius:8px;"></td></tr>')


def second(o, k):
    return f'<br><span style="font-weight:500;color:{MUTED};">{e(o[k])}</span>' if o.get(k) else ""


def card(o):
    bg, fg, lbl = FIT.get(o["fit"], FIT["média"])
    return f'''<tr><td style="padding:0 0 12px 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid {LINE};border-radius:8px;">
<tr><td style="padding:14px 16px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
    <td style="font-family:{FONT};font-size:11px;font-weight:700;letter-spacing:.6px;color:{MUTED};">{badge(o)}{e(o["num"])} &nbsp;&middot;&nbsp; {e(o["line"])}</td>
    <td align="right"><span style="background:{bg};color:{fg};border-radius:12px;padding:3px 9px;font-family:{FONT};font-size:9.5px;font-weight:700;letter-spacing:.5px;">{lbl}</span></td>
  </tr></table>
  <div style="font-family:{FONT};font-size:15px;line-height:21px;font-weight:700;color:{NAVY};padding-top:6px;">{e(o["title"])}{second(o, "title2")}</div>{tags(o)}
  <div style="font-family:{FONT};font-size:13px;line-height:20px;color:{INK};padding-top:6px;">{e(o["summary"])}{second(o, "summary2")}</div>
  <div style="font-family:{FONT};font-size:12.5px;line-height:19px;color:{INK};padding-top:8px;"><span style="color:{ORANGE};font-weight:700;">{X["view"]}</span> {e(o["view"])}</div>
  <table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:10px;"><tr>
    <td style="background:{TILE};border-radius:6px;padding:6px 10px;font-family:{FONT};font-size:11.5px;font-weight:600;color:{NAVY};">{X["due"]} {e(o["deadline"])}</td>
  </tr></table>
</td></tr></table></td></tr>'''


def build(d):
    cards = "".join(card(o) for o in d["opps"])
    url = e(d["approval_url"])
    return f"""<!DOCTYPE html>
<html lang="{X["html"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{e(d['subject'])}</title></head>
<body style="margin:0;padding:0;background:{BG};">
<div style="display:none;max-height:0;overflow:hidden;">{e(d['preheader'])}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{BG};"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background:#FFFFFF;border:1px solid {LINE};border-radius:10px;overflow:hidden;">
<tr><td style="background:{NAVY};padding:26px 32px;">
  <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
    <td width="22" height="22" align="center" style="background:{ORANGE};border-radius:6px;font-family:{FONT};font-size:13px;font-weight:800;color:#FFFFFF;">H</td>
    <td style="padding-left:8px;font-family:{FONT};font-size:10.5px;font-weight:600;letter-spacing:1px;color:#B8C9DE;">HILONG BRAZIL &nbsp;&middot;&nbsp; PETRONECT</td>
  </tr></table>
  <div style="font-family:{FONT};font-size:24px;line-height:30px;font-weight:700;color:#FFFFFF;padding-top:12px;">{e(d['headline'])}</div>
  <div style="font-family:{FONT};font-size:13.5px;line-height:20px;color:#D1DEED;padding-top:6px;">{e(d['tagline'])}</div>
</td></tr>
<tr><td style="background:{AMBER};border-bottom:1px solid #F6D9B8;padding:16px 32px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
    <td valign="middle" style="font-family:{FONT};font-size:12.5px;line-height:18px;color:{INK};">{X["how"]}</td>
    <td align="right" valign="middle" style="padding-left:12px;white-space:nowrap;"><a href="{url}" style="display:inline-block;background:{NAVY};color:#FFFFFF;text-decoration:none;font-family:{FONT};font-size:12px;font-weight:700;padding:11px 18px;border-radius:6px;">{X["btn"]} &rarr;</a></td>
  </tr></table>
</td></tr>
{map_block(d)}
<tr><td style="padding:22px 32px 12px 32px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{cards}</table></td></tr>
<tr><td style="padding:0 32px 24px 32px;font-family:{FONT};font-size:11.5px;line-height:17px;color:{MUTED};">{e(d['note'])}</td></tr>
<tr><td style="background:{BG};padding:20px 32px;">
  <div style="font-family:{FONT};font-size:14px;font-weight:700;color:{NAVY};">Li Marcitao</div>
  <div style="font-family:{FONT};font-size:11.5px;line-height:16px;color:{MUTED};padding-top:4px;">{X["role"]}</div>
</td></tr>
</table></td></tr></table></body></html>"""


def text(d):
    out = [d["headline"], d["tagline"], "", X["url_t"] + d["approval_url"],
           X["how_t"], ""]
    if d.get("map_url"):
        out += ["Mapa dos locais de entrega: " + d["map_url"], ""]
    for o in d["opps"]:
        tg = [x for x in (CADEIA.get(o.get("cadeia")), TIPO.get(o.get("tipo")), AMB.get(o.get("ambiente")), TIME.get(o.get("tipo")),
                          ppu_tag(o) if "ppu" in o else None) if x]
        out += [(f'[{o["n"]}] ' if o.get("n") else "") + f'{o["num"]} · {o["line"]} · {X["fit_t"]} {o["fit"] if X is PT else ("high" if o["fit"] == "alta" else "medium")}', o["title"]] + ([o["title2"]] if o.get("title2") else []) + ([" · ".join(tg)] if tg else []) + [o["summary"]] + ([o["summary2"]] if o.get("summary2") else []) + [
                X["view"] + " " + o["view"], X["due"] + " " + o["deadline"], ""]
    out += [d["note"], "", "Li Marcitao — Hilong Brazil"]
    return "\n".join(out)


if __name__ == "__main__":
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    if len(sys.argv) > 4 and sys.argv[4] == "en":
        d = to_en(d)
    open(sys.argv[2], "w", encoding="utf-8").write(build(d))
    open(sys.argv[3], "w", encoding="utf-8").write(text(d))
    print(d["subject"])
