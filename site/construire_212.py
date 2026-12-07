# Les écrans animés du site, comme la 2.1.2 les dessine (le Swift fait foi), dans une langue de l'app :
#   01 caméra · 02 menu · 03 phrase au serveur · 05 ticket · 06 panneau · 07 produit · 08 appareil · 09 Ask staff
#   · 10 choix de la langue.
# Contenu : de vrais scans 2.1.2 (scan_212.py → resultats_212/<langue>/{menu,ticket,panneau,produit,appareil}.json).
# Textes de l'app : ses Localizable.strings, le pack Ask Staff, les règles de la phrase au serveur, les dessins
# phrase_* (tout est LU dans Scani_IOS, rien n'y est écrit).
#
#   python3 construire_212.py          → toutes les langues qui ont leurs résultats
#   python3 construire_212.py en fr    → seulement celles-là
#
# Contrat avec la page (index.html) inchangé : elle envoie « jouer » / « reset », l'écran répond {pret: chemin}.
# Au repos l'écran n'est jamais vide (fantômes à 18 %, ou l'état final).
#
# Sources Swift (Scani_IOS/AppleOCRTest, 2.1.2) :
#   coquille des résultats (✕ / vignette / …, mention IA)   Features/Result/ResultShared.swift  CoquilleResultat, VignetteBarre
#   en-tête, ronds en verre                                  UI/Verre.swift  EnTeteFixe, GlypheRond, EnTeteResultat
#   menu                                                     Features/Result/MenuResultView.swift  RangeeChips, OngletTrait,
#                                                            MenuItemRow, cartPill, phrasesOverlay, CasePhrase
#   ligne d'article, titre de section, affiche serveur       ResultShared.swift  LigneArticle, TitreSection, AfficheServeur
#   ticket                                                   Features/Result/TicketResultView.swift  TeteTicket, SoucheTicket
#   texte qui coule                                          ResultShared.swift  TexteQuiCoule, EcranFlux
#   carte socle (panier, Ask staff)                          UI/CarteFlottante.swift  CarteSocle, PilluleAction
#   caméra et feuille des langues                            Features/Camera/CameraView.swift
import html, json, os, re, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
APP = os.path.expanduser('~/Developer/Scani/Scani_IOS/AppleOCRTest/')        # lu seulement
NOMS = json.load(open(os.path.expanduser('~/Developer/Scani/Scani_Data/bancs/captures-2026-09-30/noms_langues.json')))
RESULTATS = os.path.join(ICI, 'resultats_212')
RTL = {'ar', 'he', 'ur'}
VITESSE = 520     # TexteQuiCoule.vitesse (caractères/s)
FONDU = 22        # TexteQuiCoule.fondu (caractères)
esc = html.escape

# Couleurs de l'app, mode clair (Assets.xcassets/Colors)
C = dict(textPrimary='#1C1C1E', textSecondary='rgba(28,28,30,.65)', textTertiary='rgba(28,28,30,.45)',
         background='#F2F2F7', backgroundListe='#FFFFFF', surface='#FFFFFF', divider='#DEDEE2',
         fillNeutral='#DEDEE2', brand='#017293', onBrand='#FFFFFF', critical='#B31721')


def chaines(langue):
    """Localizable.strings de l'app → dict."""
    t = open(f'{APP}{langue}.lproj/Localizable.strings', encoding='utf-8').read()
    return {m.group(1): m.group(2).replace('\\"', '"') for m in re.finditer(r'^"(.+?)"\s*=\s*"(.*)";\s*$', t, re.M)}


def resultat(langue, nom):
    f = os.path.join(RESULTATS, langue, f'{nom}.json')
    return json.load(open(f, encoding='utf-8')) if os.path.isfile(f) else None


# =============================================================================== les symboles (SF Symbols dessinés)

def svg(taille, corps, trait=None, plein=None, largeur=None, vb='0 0 24 24'):
    a = f'width="{largeur or taille}" height="{taille}" viewBox="{vb}"'
    if trait: a += f' fill="none" stroke="{trait[0]}" stroke-width="{trait[1]}" stroke-linecap="round" stroke-linejoin="round"'
    if plein: a += f' fill="{plein}"'
    return f'<svg {a}>{corps}</svg>'


def s_xmark(c, t=17, e=2.6): return svg(t, '<path d="M5 5l14 14M19 5 5 19"/>', (c, e))
def s_ellipsis(c): return svg(20, '<circle cx="4.5" cy="12" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="19.5" cy="12" r="2"/>', plein=c)
def s_plus(c, t=15, e=2.6): return svg(t, '<path d="M12 4v16M4 12h16"/>', (c, e))
def s_fork_knife(c, t=19):
    return svg(t, '<path d="M7 3v7.5M4.5 3v5.2a2.5 2.5 0 0 0 5 0V3M7 10.7V21"/><path d="M17 21V3c-2.2 1.2-3.3 3.6-3.3 6.6v4.2H17"/>', (c, 1.5))
def s_bag(c, t=19):
    return svg(t, '<path d="M5.2 8h13.6l-.9 12.2a1 1 0 0 1-1 .9H7.1a1 1 0 0 1-1-.9L5.2 8Z"/><path d="M8.8 10.5V7a3.2 3.2 0 0 1 6.4 0v3.5"/>', (c, 1.5))
def s_cart(c, t=16):
    return svg(t, '<path d="M2.5 3.5h2.6l2.3 11.3a1.4 1.4 0 0 0 1.4 1.1h8.6a1.4 1.4 0 0 0 1.4-1.1L20.5 7H6"/><circle cx="9.3" cy="19.6" r="1.4"/><circle cx="17.3" cy="19.6" r="1.4"/>', (c, 2.3))
def s_doc_text(c, t=16):
    return svg(t, '<path d="M6.5 3h7.5l4.5 4.5V20a1 1 0 0 1-1 1h-11a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1Z"/><path d="M14 3v4.5h4.5M8.5 12.5h7M8.5 16h7"/>', (c, 2.2))
def s_bubble(c, t=16):
    return svg(t, '<path d="M12 3.5c-5 0-9 3.3-9 7.4 0 2.4 1.3 4.5 3.4 5.9-.2 1.4-.9 2.7-2 3.7 2 0 3.9-.7 5.3-1.8.8.2 1.5.2 2.3.2 5 0 9-3.3 9-7.4S17 3.5 12 3.5Z"/>', plein=c)
def s_check(c, t=14, e=2.8): return svg(t, '<path d="M4.5 12.5l5 5L19.5 6.5"/>', (c, e))
def s_cercle_coche(c, fond):
    return svg(24, f'<circle cx="12" cy="12" r="10.5" fill="{c}"/><path d="M7.4 12.4l3.2 3.2 6-6.6" fill="none" stroke="{fond}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
def s_cercle(c): return svg(24, '<circle cx="12" cy="12" r="10.2"/>', (c, 1.6))
def s_info_plein(c, fond):
    return svg(22, f'<circle cx="12" cy="12" r="10.5" fill="{c}"/><path d="M12 10.6v6.2" stroke="{fond}" stroke-width="2.2" stroke-linecap="round"/><circle cx="12" cy="7.3" r="1.4" fill="{fond}"/>')
def s_fleche_gauche(c): return svg(22, '<path d="M20 12H4.5M11 5.2 4.2 12l6.8 6.8"/>', (c, 1.7))
def s_hautparleur(c):
    return svg(22, '<path d="M3.5 9.2h3.2L11.2 5v14l-4.5-4.2H3.5Z" fill="%s" stroke="none"/><path d="M14.8 9a4.2 4.2 0 0 1 0 6M17.6 6.4a8 8 0 0 1 0 11.2"/>' % c, (c, 2.1))
def s_eclair_barre(c):
    return svg(22, '<path d="M13.4 2.8 6.2 13h5.2l-1 8.2 3.7-5.3M15.7 12.4l2.1-3H13l.9-4"/><path d="M3.5 3.5l17 17"/>', (c, 1.8))
def s_horloge(c): return svg(22, '<circle cx="12" cy="12" r="9"/><path d="M12 6.8V12l3.6 2.2"/>', (c, 1.8))
def s_demitour(c): return svg(25, '<path d="M9 14.5 4 9.5l5-5"/><path d="M4.5 9.5h10a5.5 5.5 0 0 1 0 11H11"/>', (c, 1.5))
def s_carre_question(c):
    return svg(25, '<rect x="3.5" y="3.5" width="17" height="17" rx="3" stroke-dasharray="2.6 2.4"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.4 2.3c-.6.3-1 .8-1 1.5v.6"/><circle cx="12" cy="16.6" r=".4" fill="%s"/>' % c, (c, 1.4))
def s_deux_personnes(c):
    return svg(25, '<circle cx="9" cy="8" r="3.4"/><path d="M2.8 19.5c.4-3.4 2.9-5.4 6.2-5.4s5.8 2 6.2 5.4Z"/><path d="M15.6 4.9a3.4 3.4 0 0 1 0 6.3M17.4 14.4c2.2.6 3.6 2.4 3.9 5.1h-3"/>', (c, 1.4))


# =============================================================================== le cadre commun

def etat(couleur):
    """La barre d'état 9:41 des écrans du site (construire_ecrans.py), à l'identique."""
    return f"""<div class="a-etat" dir="ltr" style="position:absolute;top:0;left:0;width:393px;height:54px;color:{couleur};z-index:20">
<div style="position:absolute;top:11px;left:133.5px;width:126px;height:37px;border-radius:19px;background:#000"></div>
<div style="position:absolute;top:0;left:52px;height:54px;display:flex;align-items:center;font-size:17px;font-weight:600">9:41</div>
<div style="position:absolute;top:0;right:30px;height:54px;display:flex;align-items:center;gap:6px">
<svg fill="{couleur}" height="12" viewBox="0 0 18 12" width="18"><rect height="4" rx="1" width="3" x="0" y="8"></rect><rect height="6.5" rx="1" width="3" x="5" y="5.5"></rect><rect height="9" rx="1" width="3" x="10" y="3"></rect><rect height="12" rx="1" width="3" x="15" y="0"></rect></svg>
<svg fill="{couleur}" height="12" viewBox="0 0 16 12" width="16"><path d="M8 11.5 5.6 9a3.4 3.4 0 0 1 4.8 0L8 11.5Z"></path><path d="M3.3 6.8a6.7 6.7 0 0 1 9.4 0l-1.3 1.3a4.9 4.9 0 0 0-6.8 0L3.3 6.8Z"></path><path d="M1 4.5a10 10 0 0 1 14 0l-1.3 1.3a8.2 8.2 0 0 0-11.4 0L1 4.5Z"></path></svg>
<svg fill="{couleur}" height="13" viewBox="0 0 27 13" width="27"><rect fill="none" height="12" opacity="0.4" rx="3.5" stroke="{couleur}" width="23" x="0.5" y="0.5"></rect><rect height="9" rx="2" width="20" x="2" y="2"></rect><path d="M25 4.5v4c.8-.3 1.3-1.1 1.3-2s-.5-1.7-1.3-2Z" opacity="0.4"></path></svg>
</div></div>
<div style="position:absolute;bottom:8px;left:129.5px;width:134px;height:5px;border-radius:3px;background:{couleur};z-index:20"></div>"""


def barre_resultat(photo, fond_plein=None):
    """boutonsEnTete (ResultShared) : ✕ (GlypheRond 44, +6 du bord), la vignette 52 (coins 13), « … » (GlypheRond).
    Le HStack a 16 de marge ; les deux Spacer centrent la vignette entre le ✕ et le « … » (centre x 199,5)."""
    fond = f'background:{fond_plein};' if fond_plein else ''
    return (f'<div class="barre" style="{fond}"><div class="rond">{s_xmark(C["textPrimary"])}</div>'
            f'<img class="vignette" src="../../img/{photo}" alt=""/><div class="rond">{s_ellipsis(C["textPrimary"])}</div></div>')


def mention(c, fond):
    """La mention IA (CoquilleResultat) : 11 pt textSecondary, dans la zone sûre du bas (34), sur le fond de l'écran."""
    return f'<div class="mention" style="background:{fond}">{esc(c["ai_disclaimer"])}</div>'


def pilule(contenu, calme=False, bas=42):
    """PilluleAction (CarteFlottante) : bouton large, verre teinté brand (glassProminent) ; « calme » = verre simple.
    Posée 8 au-dessus du bas de la liste (818 sans pub) : y 762 → 810."""
    return f'<div class="a-fade pilule-place" style="bottom:{bas}px"><div class="pilule{" calme" if calme else ""}">{contenu}</div></div>'


CSS = """
html,body{margin:0;background:transparent!important;overflow:hidden}
body{font-family:-apple-system,"SF Pro Text",system-ui,sans-serif;-webkit-font-smoothing:antialiased;color:#1C1C1E}
svg{display:block;flex-shrink:0}
.ecran{width:393px;height:852px;position:relative;overflow:hidden;background:#FFFFFF}
/* la barre du haut des résultats : ✕ / vignette / … (y 59 → 103) */
.barre{position:absolute;top:59px;left:0;right:0;height:44px;padding:0 16px;display:flex;align-items:center;justify-content:space-between;z-index:6}
.rond{width:44px;height:44px;border-radius:22px;display:flex;align-items:center;justify-content:center;
  background:rgba(255,255,255,.86);box-shadow:0 0 0 .5px rgba(0,0,0,.06),0 2px 10px rgba(0,0,0,.08)}
.barre .rond:first-child{margin-inline-start:6px}
.vignette{width:52px;height:52px;border-radius:13px;object-fit:cover;display:block;position:relative;z-index:6}
.mention{position:absolute;left:0;right:0;bottom:0;height:34px;display:flex;align-items:center;justify-content:center;
  font-size:11px;color:rgba(28,28,30,.65);white-space:nowrap;z-index:15}
.pilule-place{position:absolute;left:0;right:0;display:flex;justify-content:center;z-index:8}
.pilule{height:48px;padding:0 20px;border-radius:24px;background:#017293;color:#FFFFFF;display:flex;align-items:center;gap:6px;
  font-size:15px;font-weight:600;white-space:nowrap;box-shadow:0 0 0 .5px rgba(255,255,255,.25) inset,0 4px 14px rgba(1,114,147,.25)}
.pilule.calme{background:rgba(255,255,255,.9);color:#1C1C1E;box-shadow:0 0 0 .5px rgba(0,0,0,.08),0 3px 12px rgba(0,0,0,.10)}
.pilule .pt{opacity:.6}
.chiffres{font-variant-numeric:tabular-nums}
.sans-etat .a-etat{visibility:hidden}
/* ---- les animations (contrat du site) ---- */
.a-cell,.a-fade{opacity:.18;transition:opacity .15s ease-out}
.a-cell.on,.a-fade.on{opacity:1}
.a-fade{transition-duration:.3s}
.a-mot{opacity:.18;transition:opacity .3s ease-out}
.a-mot[data-c]{transition:opacity .08s linear}
.a-mot.on{opacity:1}
.puce-rond.on{transition:none}
.a-monte{transition:translate .5s cubic-bezier(.2,.9,.3,1)}
.a-monte.bas{translate:0 105%}
.a-voile{transition:opacity .3s ease-out}
.a-voile.bas{opacity:0}
@media (prefers-reduced-motion:reduce){.a-cell,.a-fade,.a-mot,.a-monte,.a-voile{transition:none!important}}
"""

JS = """
(function () {
  const Q = s => [...document.querySelectorAll(s)];
  const V = %d, F = %d;
  const cells = Q('.a-cell'), fades = Q('.a-fade'), mots = Q('.a-mot'), tete = mots.filter(m => m.dataset.c != null),
        libres = mots.filter(m => m.dataset.c == null), montes = Q('.a-monte,.a-voile');
  const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let minuteurs = [], boucle = null;
  const plus = (el, d) => minuteurs.push(setTimeout(() => el.classList.add('on'), d));
  const sec = (els, f) => { els.forEach(el => el.style.transition = 'none'); f(); document.body.offsetWidth; els.forEach(el => el.style.transition = ''); };
  // AU REPOS : l'état final des feuilles (montées), les cellules et le texte en fantômes.
  function reset() {
    minuteurs.forEach(clearTimeout); minuteurs = [];
    if (boucle) cancelAnimationFrame(boucle); boucle = null;
    sec([...cells, ...fades, ...mots, ...montes], () => { [...cells, ...fades, ...mots].forEach(el => el.classList.remove('on')); montes.forEach(el => el.classList.remove('bas')); });
  }
  function jouer() {
    reset();
    if (calme) { [...cells, ...fades, ...mots].forEach(el => el.classList.add('on')); return; }
    let t = 250;
    if (montes.length) {
      // la feuille repart d'en bas, puis monte (CarteSocle : ressort 0,3 / 0,9 ; feuille d'iOS)
      sec(montes, () => montes.forEach(el => el.classList.add('bas')));
      minuteurs.push(setTimeout(() => montes.forEach(el => el.classList.remove('bas')), 200));
      t += 450;
    }
    cells.forEach((el, i) => plus(el, t + i * 90));
    t += cells.length * 90;
    libres.forEach((el, i) => plus(el, t + i * 160));
    t += libres.length * 160;
    fades.forEach((el, i) => plus(el, t + i * 300));
    if (tete.length) {
      // la tête d'écriture de TexteQuiCoule : chaque mot s'allume quand elle l'atteint, en fondu sur sa longueur + 22
      const vus = tete.filter(el => el.getBoundingClientRect().top < innerHeight);
      tete.filter(el => !vus.includes(el)).forEach(el => el.classList.add('on'));
      vus.forEach(el => { if (!el.classList.contains('puce-rond')) el.style.transitionDuration = ((+el.dataset.n + F) / V).toFixed(3) + 's'; });
      let i = 0; const t0 = performance.now() + 250;
      const pas = now => {
        const h = (now - t0) / 1000 * V;
        while (i < vus.length && +vus[i].dataset.c <= h) vus[i++].classList.add('on');
        boucle = i < vus.length ? requestAnimationFrame(pas) : null;
      };
      boucle = requestAnimationFrame(pas);
    }
  }
  addEventListener('message', e => { if (e.data === 'jouer') jouer(); if (e.data === 'reset') reset(); });
  parent.postMessage({pret: location.pathname}, '*');
})();
""" % (VITESSE, FONDU)


def page(langue, corps, css='', fond='#FFFFFF', sens=True):
    d = ' dir="rtl"' if sens and langue in RTL else ''
    return f"""<!DOCTYPE html>
<html lang="{langue}"><head><meta charset="utf-8"/>
<style>{CSS}{css}</style></head>
<body><div class="ecran"{d} style="background:{fond}">
{corps}
</div><script>{JS}</script></body></html>
"""


# =============================================================================== les prix (ConventionPrix)

def prix_nu(p, symbole='¥'):
    """chiffresNusPrix : la plus longue suite de chiffres, points, virgules ; habillée du symbole (¥ devant, collé)."""
    meilleur = max(re.findall(r'[\d.,]+', p or '') or [''], key=len).strip('.,')
    return f'{symbole}{meilleur}' if meilleur else ''


def montant(v, symbole='¥'):
    """ConventionPrix.montant (0 décimale) : séparateur de milliers seulement à 5 chiffres et plus."""
    s = str(int(round(v)))
    return symbole + (f'{int(s):,}' if len(s) >= 5 else s)


def valeur(p):
    m = max(re.findall(r'[\d.,]+', p or '') or ['0'], key=len).replace(',', '')
    try: return float(m.strip('.'))
    except ValueError: return 0.0


# =============================================================================== la ligne d'article (LigneArticle)

def ligne_article(titre, prix, symbole, accessoire, carte=None, sous_texte='', sans_prix=''):
    """LigneArticle : vignette 56 (coins 12, fillNeutral + symbole à 25 % de textSecondary), titre 15 medium (2 lignes),
    sous-texte 13 textTertiary, prix 15 semibold à chiffres fixes ; padding 16|12 (carte) / 12 / 9.
    Dans une carte (ticket) : fond surface, filet d'un pixel indenté de 80 sauf sous la dernière."""
    pale = 'rgba(28,28,30,.1625)'
    icone = s_fork_knife(pale) if symbole == 'fork.knife' else s_bag(pale)
    st = f'<div class="art-st">{esc(sous_texte)}</div>' if sous_texte else ''
    px = (f'<div class="art-prix chiffres">{esc(prix)}</div>' if prix else
          f'<div class="art-sansprix">{esc(sans_prix)}</div>' if sans_prix else '')
    classe = 'art' + (f' carte {carte}' if carte else '')
    return (f'<div class="{classe} a-cell"><div class="art-l"><div class="art-v">{icone}</div>'
            f'<div class="art-t"><div class="art-titre">{esc(titre)}</div>{st}{px}</div>{accessoire}</div></div>')


CSS_ARTICLE = """
.art{position:relative}
.art-l{display:flex;align-items:center;gap:12px;padding:9px 12px 9px 16px}
.art.carte .art-l{padding-left:12px}
.art-v{width:56px;height:56px;border-radius:12px;background:#DEDEE2;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.art-t{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
.art-titre{font-size:15px;font-weight:500;line-height:17.9px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.art-st{font-size:13px;line-height:15.5px;color:rgba(28,28,30,.45);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.art-prix{font-size:15px;font-weight:600;line-height:17.9px;padding-top:2px}
.art.carte{margin:0 16px;background:#FFFFFF}
.art.carte.milieu::after{content:"";position:absolute;left:80px;right:0;bottom:0;height:.5px;background:#DEDEE2}
.art.carte.milieu{padding-bottom:.33px}
.art.carte.bas{padding-bottom:4px;border-radius:0 0 22px 22px}
"""


# =============================================================================== 02 · le menu

def items_menu(o):
    """AppState.itemsDeMenu : une ligne par plat (o, t, p, cc → description), dans l'ordre des catégories."""
    vus, rangs = set(), []
    for cat in o.get('categories') or []:
        for it in cat.get('items') or []:
            cle = (it.get('t'), it.get('p'), cat.get('c'), tuple(it.get('cc') or []))
            if cle in vus: continue
            vus.add(cle)
            rangs.append({'o': it.get('o', ''), 't': it.get('t', ''), 'p': it.get('p', ''), 'c': cat.get('c') or '',
                          'd': ' · '.join(it.get('cc') or [])})
    return rangs


# Le panier montré (02, 03) : le 1er plat ×1 puis le 3e ×2, ajoutés dans cet ordre (cartOrder).
PANIER = [(0, 1), (2, 2)]


def onglets_menu(rangs, c):
    cats = []
    for r in rangs:
        if r['c'] and r['c'] not in cats: cats.append(r['c'])
    return cats or [c['menu_tab']]


def corps_menu(langue, o, c, panier):
    """MenuResultView en liste : en-tête plein blanc (EnTeteFixe(fond: backgroundListe)), rangée d'onglets à trait
    (RangeeChips / OngletTrait), titres de section (TitreSection), plats (MenuItemRow → LigneArticle sans carte)."""
    rangs = items_menu(o)
    cats = onglets_menu(rangs, c)
    quantite = {i: q for i, q in panier}
    # La rangée : pas de « i » (pas de note) → les onglets commencent à x 0 ; le premier est actif (liste en haut).
    onglets = ''.join(f'<div class="onglet a-cell{" actif" if k == 0 else ""}">{esc(t)}</div>' for k, t in enumerate(cats))
    notes = [n for n in (o.get('notes') or []) if n]
    tete = ''
    if notes:
        # OngletNote : cadre 48 à x 20 (centre 44), info.circle.fill 22 textSecondary, pastille brand du nombre.
        tete = (f'<div class="onglet-note"><div style="position:relative">{s_info_plein(C["textSecondary"], "#FFFFFF")}'
                f'<div class="pastille chiffres">{min(len(notes), 9) if len(notes) <= 9 else "9+"}</div></div></div>')
    h = [f'<div class="rangee">{tete}<div class="onglets">{onglets}</div></div>']
    liste, derniere = [], None
    for i, r in enumerate(rangs):
        if r['c'] != derniere:
            derniere = r['c']
            if r['c']: liste.append(f'<div class="titre-section a-cell">{esc(r["c"])}</div>')
        q = quantite.get(i, 0)
        acc = (f'<div class="slot badge">{q}</div>' if q else f'<div class="slot">{s_plus(C["textPrimary"])}</div>')
        liste.append(ligne_article(r['t'], prix_nu(r['p']), 'fork.knife', acc, sous_texte=r['d'], sans_prix=c['price_ask']))
        if len(liste) > 14: break
    h.append(f'<div class="liste">{"".join(liste)}</div>')
    return '\n'.join(h)


CSS_MENU = CSS_ARTICLE + """
.entete-plein{position:absolute;top:0;left:0;right:0;height:151px;background:#FFFFFF;z-index:4}
.rangee{position:absolute;top:103px;left:0;right:0;height:48px;display:flex;background:#FFFFFF;z-index:5;
  box-shadow:inset 0 -1px 0 #DEDEE2}
.onglets{display:flex;overflow:hidden;flex:1}
.onglet{position:relative;height:48px;min-width:56px;box-sizing:border-box;padding:0 17px;display:flex;align-items:center;justify-content:center;
  font-size:14px;line-height:16.7px;color:rgba(28,28,30,.65);white-space:nowrap;flex-shrink:0}
.onglet.actif{color:#1C1C1E}
.onglet.actif::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:#1C1C1E}
.onglet-note{width:48px;height:48px;margin-left:20px;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.pastille{position:absolute;left:11.8px;top:-6px;min-width:18px;height:18px;padding:0;border-radius:9px;background:#017293;color:#FFF;
  font-size:13px;font-weight:600;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px #F2F2F7}
.liste{position:absolute;top:151px;left:0;right:0}
.titre-section{font-size:20px;font-weight:700;line-height:23.9px;padding:20px 16px 6px}
.slot{width:32px;height:32px;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.slot.badge{border-radius:16px;background:#1C1C1E;color:#FFFFFF;font-size:13px;font-weight:700}
.art-sansprix{font-size:15px;line-height:17.9px;color:rgba(28,28,30,.65);padding-top:2px}
"""


def ecran_menu(langue, c, o, panier=PANIER, pour_staff=False):
    corps = corps_menu(langue, o, c, [] if pour_staff else panier)
    if pour_staff:
        bouton = pilule(f'{s_bubble(C["textPrimary"])}<span>{esc(c["ask_staff"])}</span>', calme=True)
    else:
        n = sum(q for _, q in panier)
        bouton = pilule(f'{s_cart("#FFFFFF")}<span>{esc(c["view_order"])}</span><span class="pt">·</span><span>{max(1, n)}</span>')
    return (f'<div class="entete-plein"></div>{barre_resultat("menu.jpg")}{corps}{bouton}'
            f'{mention(c, "#FFFFFF")}')


# =============================================================================== 03 · la phrase au serveur

REGLES = json.load(open(APP + 'OrderSentenceData/order_sentence_rules_50_languages.json', encoding='utf-8'))['languages']
# Les mots de NLTokenizer (supposés) pour les plats du panier du site ; ailleurs, un caractère = un mot.
# `groupesInsecables` les regroupe ensuite : un mot tout en hiragana, ou sans lettre ni chiffre, s'accroche au précédent.
MOTS_JA = {'本日の刺身盛り合わせ': ['本日', 'の', '刺身', '盛り合わせ'], '和牛のたたき': ['和牛', 'の', 'たたき'],
           'お願いします。': ['お願い', 'し', 'ます', '。']}


def phrase_serveur(plats, langue_menu='ja'):
    """OrderSentenceEngine.build (règles du JSON) : → (morceaux [(texte, genre)], groupes)."""
    R = REGLES[langue_menu]
    regle = R['item']['natural']['rules'][0]
    repli = any(q > regle['max'] for _, q in plats)
    parts = [(R['item']['fallback'] if repli else regle['template']).replace('{item}', o).replace('{qty}', str(q)) for o, q in plats]
    phrase = R['sentence_fallback' if repli else 'sentence']
    avant, apres = phrase.split('{list}')
    m = [(avant, 'ouv')] if avant else []
    for i, p in enumerate(parts):
        m.append((p, 'plat'))
        if i < len(parts) - 1:
            m.append((R['list']['two'] if len(parts) == 2 else (R['list']['middle'] if i < len(parts) - 2 else R['list']['last']), 'lien'))
    if apres: m.append((apres, 'fin'))
    return m


def groupes_ja(t):
    """groupesInsecables (ResultShared) en japonais, sur les mots de MOTS_JA (un caractère sinon ; chiffres collés)."""
    mots_, i = [], 0
    while i < len(t):
        for nom, ms in MOTS_JA.items():
            if t.startswith(nom, i):
                mots_ += ms; i += len(nom); break
        else:
            j = i + 1
            while t[i].isdigit() and j < len(t) and t[j].isdigit(): j += 1
            mots_.append(t[i:j]); i = j
    accroche = lambda m: all(not ch.isalnum() for ch in m) or all('ぁ' <= ch <= 'ゟ' or ch == 'ー' for ch in m)
    groupes, attente = [], ''
    for m in mots_:
        if accroche(m):
            if groupes: groupes[-1] += m
            else: attente += m
        else:
            groupes.append(attente + m); attente = ''
    if attente: groupes.append(attente)
    return groupes


def ecran_phrase(langue, c, o):
    """CarteSocle page 2 (titre « Show to staff ») + AfficheServeur : padding 20, phrase en gras à la taille du plus
    long groupe (base min(64, 353/6,3), réglée pour tenir dans 349), liens à 0,8 × et 40 %, fin en brand ; en bas,
    le haut-parleur (verre rond) et « Ordered » (glassProminent brand), bas à 818 − 20."""
    rangs = items_menu(o)
    plats = [(rangs[i]['o'], q) for i, q in PANIER]
    morceaux = phrase_serveur(plats)
    # Les groupes du texte, et la taille : base 56,03 ; le plus long groupe en gras plein-chasse (1 em par caractère).
    base = min(64, 353 / 6.3)
    plain = ''.join(t for t, _ in morceaux)
    plus_long = max(len(x) for x in groupes_ja(plain)) * base     # largeurPlusLongMot(plain) : 1 em par caractère
    taille = max(min(base, 28), int(base * 349 / plus_long)) if plus_long > 349 else base
    h = []
    for t, genre in morceaux:
        st = {'plat': 'font-weight:700', 'ouv': 'font-weight:500;color:rgba(28,28,30,.7)',
              'lien': f'font-size:{taille * 0.8:.1f}px;color:rgba(28,28,30,.4)', 'fin': 'font-weight:700;color:#017293'}[genre]
        gs = '<wbr>'.join(f'<span class="g">{esc(x)}</span>' for x in groupes_ja(t))
        h.append(f'<span class="a-mot" style="{st}">{gs}</span><wbr>')
    corps = f"""
<div class="voile-heure"></div>
<div class="socle">
  <div class="socle-tete"><div class="rond42">{s_fleche_gauche(C['textPrimary'])}</div><div class="socle-titre">{esc(c['show_to_staff'])}</div></div>
  <div class="affiche" lang="ja" style="font-size:{taille}px;line-height:{taille * 1.1934 + 8:.1f}px">{''.join(h)}</div>
  <div class="boutons a-fade"><div class="hp">{s_hautparleur(C['textPrimary'])}</div><div class="termine">{s_check('#FFFFFF', 14, 2.8)}<span>{esc(c['order_done'])}</span></div></div>
</div>
{mention(c, '#FFFFFF')}"""
    return corps, plain


CSS_SOCLE = """
.voile-heure{position:absolute;top:0;left:0;right:0;height:83px;background:#CCCCCC}
.socle{position:absolute;top:59px;left:0;right:0;bottom:0;background:#FFFFFF;border-radius:24px 24px 0 0;z-index:3}
.socle-tete{position:relative;height:66px;box-sizing:border-box;padding:14px 16px 10px;display:flex;align-items:center}
.socle-titre{position:absolute;left:60px;right:60px;top:14px;height:42px;display:flex;align-items:center;justify-content:center;
  font-size:17px;font-weight:600;white-space:nowrap;overflow:hidden}
.rond42{width:42px;height:42px;border-radius:21px;background:rgba(28,28,30,.0675);display:flex;align-items:center;justify-content:center}
.affiche{position:absolute;top:86px;left:20px;right:20px;direction:ltr}
.affiche .g{white-space:nowrap}
.boutons{position:absolute;left:20px;right:20px;bottom:54px;height:48px;display:flex;gap:10px}
.hp{width:48px;height:48px;border-radius:24px;background:rgba(28,28,30,.0675);display:flex;align-items:center;justify-content:center}
.termine{flex:1;height:48px;border-radius:24px;background:#017293;color:#FFF;display:flex;align-items:center;justify-content:center;gap:8px;
  font-size:15px;font-weight:600}
"""


# =============================================================================== 09 · Ask staff (phrases rapides)

PACK = json.load(open(APP + 'AskStaffData/02_staff_phrases_50_languages.json', encoding='utf-8'))
# PhrasesRapides.forme (MenuResultView) : symbole SF, clé du pack, dessin de l'app
FORME = [('arrow.uturn.backward', 'not_my_order', ''), ('questionmark.square.dashed', 'missing_dish', ''),
         ('person.2', 'split_bill', ''), ('toilet', 'toilet', 'phrase_toilet'), ('drop', 'water', 'phrase_water'),
         ('star', 'recommend', 'phrase_recommend'), ('flame', 'popular', 'phrase_popular'),
         ('repeat', 'same_again', 'phrase_same_again'), ('yensign.circle', 'bill', 'phrase_bill'),
         ('creditcard', 'card', 'phrase_card'), ('takeoutbag.and.cup.and.straw', 'to_go', 'phrase_to_go'),
         ('hand.thumbsup', 'delicious', 'phrase_delicious'), ('thermometer.low', 'less_spicy', 'phrase_less_spicy'),
         ('frying.pan', 'well_done', 'phrase_well_done'), ('cup.and.saucer', 'sauce_apart', 'phrase_sauce_side')]
SF_DESSINES = {'arrow.uturn.backward': s_demitour, 'questionmark.square.dashed': s_carre_question, 'person.2': s_deux_personnes}


def dessin(asset, cote):
    t = open(f'{APP}Assets.xcassets/{asset}.imageset/{asset}.svg', encoding='utf-8').read()
    t = t.replace('#000000', '#1C1C1E').replace('#000', '#1C1C1E')
    return re.sub(r'width="24" height="24"', f'width="{cote:.1f}" height="{cote:.1f}"', t, count=1)


def ecran_staff(langue, c, o):
    """phrasesOverlay : CarteSocle (✕ 42 17 semibold, titre « Ask staff ») sur le menu au panier vide ; grille de
    15 cases (CasePhrase) dont la taille sort de la formule de l'app pour H = 818 − 125 = 693 (sans pub) :
    rond 62, écart 52, haut 12,5 ; colonnes de (361 − 8)/3, espacement 4 ; étiquette 13 medium."""
    H, rangs_n = 693, (len(FORME) + 2) // 3
    etiquette, ecart = 26, 12
    large = (H - 20 - ecart * (rangs_n - 1)) / rangs_n - etiquette >= 58
    serre, bas = (ecart, 20) if large else (6, 8)
    rond = min(max(40, (H - bas - serre * (rangs_n - 1)) / rangs_n - etiquette), (393 - 32) / 3 - 16, 62)
    reste = H - bas - rangs_n * (rond + etiquette)
    ecart_f = min(52, max(serre, reste / (rangs_n - 1)))
    surplus = max(0, reste - ecart_f * (rangs_n - 1))
    k = rond / 58
    items = PACK['languages'].get(langue, PACK['languages']['en'])['items']
    cases = []
    for sf, cle, asset in FORME:
        icone = dessin(asset, 27 * k) if asset else SF_DESSINES[sf](C['textPrimary'])
        cases.append(f'<div class="case"><div class="case-rond" style="width:{rond:.0f}px;height:{rond:.0f}px">{icone}</div>'
                     f'<div class="case-et">{esc(items[cle]["label"])}</div></div>')
    grille = ''.join(f'<div class="grille-rang">{"".join(cases[i:i + 3])}</div>' for i in range(0, len(cases), 3))
    # Le menu dessous, tel quel (ni fantômes ni fondus : il est déjà là quand on touche « Ask staff »).
    menu = ecran_menu(langue, c, o, pour_staff=True).replace(' a-cell', '').replace('a-fade ', '')
    return f"""{menu}
<div class="voile-heure a-voile" style="background:rgba(0,0,0,.2);height:852px;z-index:9"></div>
<div class="socle a-monte" style="z-index:10">
  <div class="socle-tete"><div class="rond42">{s_xmark(C['textPrimary'], 17, 2.8)}</div><div class="socle-titre">{esc(c['ask_staff'])}</div></div>
  <div class="grille" style="padding-top:{surplus / 2:.1f}px;gap:{ecart_f:.1f}px">{grille}</div>
</div>
{mention(c, '#FFFFFF')}"""


CSS_STAFF = """
.grille{padding:0 16px;display:flex;flex-direction:column}
.grille-rang{display:flex;gap:4px}
.case{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;gap:8px}
.case-rond{border-radius:50%;background:#DEDEE2;display:flex;align-items:center;justify-content:center}
.case-et{font-size:13px;font-weight:500;line-height:15.5px;text-align:center;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
"""


# =============================================================================== 05 · le ticket

COCHES = [0, 3, 6]   # les lignes cochées (Green tea, Salmon rice ball, Fried chicken : ¥528)


def ecran_ticket(langue, c, o):
    """TicketResultView : fond background ; la carte ticket (TeteTicket : [i] « Total » 15 semibold + montant 20 bold,
    notes dépliées si le compte ne tombe pas juste ; SoucheTicket ; lignes LigneArticle en carte avec case ronde) ;
    la pilule « Show to staff · total coché » quand des lignes sont cochées."""
    achats = [a for a in (o.get('achats') or [])]
    total = prix_nu(o.get('total'))
    notes = [n for n in (o.get('notes') or []) if n]
    somme = sum(valeur(a.get('p')) for a in achats)
    tv = valeur(o.get('total'))
    ouvertes = bool(notes) and tv > 0 and abs(somme - tv) > max(1, tv * 0.005)   # compteFaux → ouvertes seules
    i_note = ''
    if notes:
        couleur = C['textPrimary'] if ouvertes else C['textSecondary']
        i_note = (f'<div class="t-i a-fade"><div style="position:relative">{s_info_plein(couleur, "#FFFFFF")}'
                  f'<div class="pastille chiffres" style="box-shadow:0 0 0 2px #FFFFFF">{len(notes) if len(notes) <= 9 else "9+"}</div></div></div>')
    notes_h = ''
    if ouvertes:
        notes_h = '<div class="t-notes a-fade">' + ''.join(f'<div>{esc(n)}</div>' for n in notes) + '</div>'
    tete = (f'<div class="t-tete"><div class="t-rangee">{i_note}<div class="t-lib">{esc(c["ticket_total"])}</div>'
            f'<div class="t-total chiffres a-fade">{esc(total)}</div></div>{notes_h}</div>'
            f'<div class="souche"><div class="souche-trait"></div></div>')
    lignes = []
    for k, a in enumerate(achats[:12]):
        coche = k in COCHES
        acc = (f'<div class="case44">{s_cercle_coche(C["brand"], "#FFFFFF") if coche else s_cercle(C["textTertiary"])}</div>')
        place = 'bas' if k == len(achats) - 1 else 'milieu'
        lignes.append(ligne_article(a.get('t', ''), prix_nu(a.get('p')), 'bag', acc, carte=place, sous_texte=a.get('reduction') or ''))
    cochees = sum(valeur(achats[k].get('p')) for k in COCHES if k < len(achats))
    bouton = pilule(f'{s_doc_text("#FFFFFF")}<span>{esc(c["show_to_staff"])}</span>'
                    + (f'<span class="pt">·</span><span class="chiffres">{montant(cochees)}</span>' if cochees else ''))
    return (f'{barre_resultat("ticket.jpg")}<div class="t-liste">{tete}{"".join(lignes)}</div>{bouton}'
            f'{mention(c, C["background"])}')


CSS_TICKET = CSS_ARTICLE + """
.t-liste{position:absolute;top:115px;left:0;right:0}
.t-tete{margin:0 16px;background:#FFFFFF;border-radius:22px 22px 0 0;padding:12px 16px 0}
.t-rangee{display:flex;align-items:center;height:24px}
.t-i{width:48px;height:48px;margin:-12px 6px -12px -13px;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.t-lib{font-size:15px;font-weight:600;line-height:17.9px;flex:1}
.t-total{font-size:20px;font-weight:700;line-height:23.9px;margin-left:8px}
.t-notes{padding-top:12px;display:flex;flex-direction:column;gap:8px;font-size:15px;line-height:17.9px;color:rgba(28,28,30,.65)}
.souche{position:relative;margin:0 16px;height:24px;background:#FFFFFF}
.souche-trait{position:absolute;left:22px;right:22px;top:11.25px;height:1.5px;background:repeating-linear-gradient(90deg,#DEDEE2 0 6px,transparent 6px 11px)}
.souche::before,.souche::after{content:"";position:absolute;top:0;width:24px;height:24px;border-radius:12px;background:#F2F2F7}
.souche::before{left:-12px}.souche::after{right:-12px}
.case44{width:44px;height:44px;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.pastille{position:absolute;left:11.8px;top:-6px;min-width:18px;height:18px;border-radius:9px;background:#017293;color:#FFF;
  font-size:13px;font-weight:600;display:flex;align-items:center;justify-content:center}
"""


# =============================================================================== 06-08 · le texte qui coule

def bloc(genre, texte, etiquette=''):
    return {'genre': genre, 'texte': texte, 'etiquette': etiquette}


def blocs_lecture(o, c=None):
    """ReadResultView.blocsFlux (SIGN, DOCUMENT…)."""
    b = []
    if o.get('titre'): b.append(bloc('titre', o['titre']))
    liste = o.get('forme') == 'liste'
    sections = o.get('sections') or []
    sans_titres = (not liste and all(not (s.get('c') or '') for s in sections)
                   and sum(len([x for x in (s.get('l') or []) if x]) for s in sections) <= 4)
    for s in sections:
        lignes = [x for x in (s.get('l') or []) if x]
        phrase, t = s.get('c') or '', s.get('t') or ''
        if liste:
            if t or phrase: b.append(bloc('puce', phrase, t))
            continue
        if not lignes and not phrase: continue
        if t and not sans_titres: b.append(bloc('section', t))
        b += [bloc('puce', x) for x in lignes]
        if phrase: b.append(bloc('paragraphe', phrase))
    return b


REGEX_DATE = re.compile(r'(?<![\d.])(20[23]\d[./\- ]*\d{1,2}([./\- ]*\d{1,2})?|\d{1,2}[./]\d{1,2}[./](20)?[23]\d|\d{1,2}/20[23]\d|[23]\d[./]\d{1,2}[./]\d{1,2})(?!\d)')
REGEX_UNITE = re.compile(r'kcal|\d\s*(g|mg|ml|%|kj|¥|円)', re.I)
ORDRE_GENRES = ['precautions', 'utilisation', 'contenu', 'composition', 'valeurs']
CLE_GENRE = {'composition': 'product_composition', 'utilisation': 'product_usage', 'precautions': 'product_precautions',
             'valeurs': 'product_values', 'contenu': 'product_contents'}


def est_date(v):
    return bool(REGEX_DATE.search(v)) and not REGEX_UNITE.search(v)


def blocs_produit(o, c):
    """ProductResultView.blocsFlux, flux fini : l'ordre de l'étiquette, « Details » en dernier, la date en tête."""
    b = []
    if o.get('produit'): b.append(bloc('titre', o['produit']))
    allergenes = [x for x in (o.get('allergenes') or []) if x]
    if allergenes:
        b.append(bloc('alerte', f"⚠︎ {c['product_allergens']} : {', '.join(allergenes)}"))
    titre_genre = lambda g: c[CLE_GENRE.get(g, 'product_details')]
    dernier, details = '', []
    for r in o.get('rubriques') or []:
        lignes = [x for x in (r.get('lignes') or []) if x.get('v')]
        if not lignes: continue
        titre = titre_genre(r.get('genre') if r.get('genre') in ORDRE_GENRES else 'autre')
        if titre == titre_genre('autre'):
            details += lignes; continue
        if titre != dernier: b.append(bloc('section', titre))
        dernier = titre
        b += [bloc('puce', x['v'], x.get('l') or '') for x in lignes]
    if details:
        b.append(bloc('section', titre_genre('autre')))
        ordre = [x for x in details if est_date(x['v'])] + [x for x in details if not est_date(x['v'])]
        b += [bloc('puce', x['v'], x.get('l') or '') for x in ordre]
    return b


def blocs_appareil(o, c):
    """DeviceResultView.blocsFlux : le nom, puis « Controls », une puce par commande utile (`utiles`)."""
    b = []
    if o.get('appareil'): b.append(bloc('titre', o['appareil']))
    touche = re.compile(r'^\s*\d\s*[A-Za-z]{0,4}\s*$')
    cs = [x for x in (o.get('commandes') or []) if x.get('t')]
    pave = len([x for x in cs if touche.match(x.get('o') or '')]) >= 5
    vus, pleines = set(), []
    for x in cs:
        if pave and touche.match(x.get('o') or ''): continue
        cle = x['t'].strip().lower()
        if cle in vus: continue
        vus.add(cle); pleines.append(x)
    if pleines:
        b.append(bloc('section', c['device_controls']))
        b += [bloc('puce', x['t'], x.get('o') or '') for x in pleines]
    return b


SANS_ESPACES = '぀-ヿ㐀-䶿一-鿿豈-﫿＀-￯가-힯'
MORCEAUX = re.compile(rf'[{SANS_ESPACES}][\s]*|[^\s{SANS_ESPACES}]+\s*|\s+')


def plein(b):
    """BlocFlux.plein : « étiquette : texte » pour une puce."""
    return f"{b['etiquette']} : {b['texte']}" if b['etiquette'] else b['texte']


def mots(b, debut):
    p, n_etiq, sortie = plein(b), len(b['etiquette']), []
    for m in MORCEAUX.finditer(p):
        gras = b['genre'] == 'puce' and n_etiq and m.start() < n_etiq
        sortie.append(f'<span class="a-mot{" e" if gras else ""}" data-c="{debut + m.start()}" data-n="{len(m.group(0))}">{esc(m.group(0))}</span>')
    return ''.join(sortie)


def rendre_blocs(blocs):
    h, debut = [], 0
    for b in blocs:
        if b['genre'] == 'puce':
            h.append(f'<div class="puce"><span class="a-mot puce-rond" data-c="{debut}" data-n="0">•</span>'
                     f'<span class="puce-texte">{mots(b, debut)}</span></div>')
        else:
            h.append(f'<div class="{b["genre"]}">{mots(b, debut)}</div>')
        debut += len(plein(b))
    return '\n'.join(h)


CSS_FLUX = """
.flux{position:absolute;top:129px;left:20px;right:20px;display:flex;flex-direction:column;align-items:stretch}
.titre{font-size:26px;font-weight:700;line-height:31px;padding-bottom:10px}
.alerte{font-size:17px;font-weight:600;line-height:20.3px;color:#B31721;padding-bottom:6px}
.section{font-size:19px;font-weight:700;line-height:22.7px;padding:18px 0 6px}
.paragraphe{font-size:17px;line-height:23.3px;padding:4px 0;margin:-1.5px 0}
.puce{display:flex;gap:10px;font-size:17px;line-height:23.3px;padding:4px 0 4px 4px;margin:-1.5px 0}
[dir=rtl] .puce{padding:4px 4px 4px 0}
.puce-texte{flex:1;min-width:0}
.a-mot.e{font-weight:600}
"""


def ecran_flux(langue, c, photo, blocs):
    return f'<div class="flux">\n{rendre_blocs(blocs)}\n</div>{barre_resultat(photo)}{mention(c, "#FFFFFF")}'


# =============================================================================== 01 · la caméra

def ecran_camera(langue, c):
    """CameraView au repos (mode sombre forcé) : aperçu 393 × 702 à y 59, coins 24 ; lampe (rond de verre 44,
    bolt.slash 18) à 16 du haut ; déclencheur (anneau 85,12 gris 60 % + liseré 1 blanc 25 %, disque blanc 71,44)
    centré (196,5 ; 701) ; barre du bas y 774 : vignette galerie 38 (coins 10, liseré 1,5), pilule de langue
    (capsule de verre 44, 15 semibold), historique (rond de verre 44, clock 18)."""
    nom = NOMS[langue][langue]
    nom = nom[:1].upper() + nom[1:]
    return f"""
<div style="position:absolute;top:59px;left:0;width:393px;height:702px;border-radius:24px;overflow:hidden"><img src="../../img/menu.jpg" style="position:absolute;left:-31px;top:-87px;width:447px;height:826px;display:block"/></div>
<div class="verre-sombre" style="position:absolute;top:75px;left:174.5px">{s_eclair_barre('#FFFFFF')}</div>
<div style="position:absolute;left:153.94px;top:658.44px;width:85.12px;height:85.12px;border-radius:50%;background:rgba(51,51,51,.6);box-shadow:inset 0 0 0 1px rgba(255,255,255,.25)"></div>
<div style="position:absolute;left:160.78px;top:665.28px;width:71.44px;height:71.44px;border-radius:50%;background:#FFFFFF"></div>
<div class="barre-cam" style="position:absolute;top:774px;left:0;right:0;height:44px">
  <div style="position:absolute;top:3px;inset-inline-start:16px;width:38px;height:38px;border-radius:10px;overflow:hidden"><img src="../../img/menu.jpg" style="width:38px;height:38px;object-fit:cover;display:block"/><div style="position:absolute;inset:0;border-radius:10px;box-shadow:inset 0 0 0 1.5px #FFF"></div></div>
  <div style="position:absolute;left:0;right:0;top:0;display:flex;justify-content:center"><div class="verre-sombre" style="width:auto;padding:0 20px;font-size:15px;font-weight:600;color:#FFF">{esc(nom)}</div></div>
  <div class="verre-sombre" style="position:absolute;top:0;inset-inline-end:16px">{s_horloge('#FFFFFF')}</div>
</div>"""


CSS_CAMERA = """
.verre-sombre{width:44px;height:44px;border-radius:22px;display:flex;align-items:center;justify-content:center;box-sizing:border-box;
  background:rgba(255,255,255,.12);box-shadow:inset 0 0 0 1px rgba(255,255,255,.2);-webkit-backdrop-filter:blur(10px) brightness(.85);backdrop-filter:blur(10px) brightness(.85)}
"""


# =============================================================================== 10 · la feuille des langues

LANGUES = list(NOMS.keys())   # les 50 (UserDefaultsManager.languesDeLecture)


def cle_tri(s):
    return ''.join(ch for ch in unicodedata.normalize('NFKD', s) if not unicodedata.combining(ch)).casefold()


def ecran_langues(langue, c):
    """La feuille .sheet (.large, coins 24, fond surface blanc) de CameraView.langueListe : pas de titre ni de
    recherche ; une List en groupes : SUGGESTED (récentes + langues du téléphone, 4 au plus) et ALL LANGUAGES
    (les 50, triées par leur nom dans la langue de l'interface) ; rangée = endonyme (17) + exonyme (15, secondaire)
    s'il diffère, coche brand 17 semibold sur la langue choisie."""
    endo = lambda k: NOMS[k][k][:1].upper() + NOMS[k][k][1:]
    exo = lambda k: NOMS[langue][k][:1].upper() + NOMS[langue][k][1:]
    suggerees = [langue] + [k for k in ['ja', 'es', 'fr', 'en'] if k != langue][:3]
    toutes = sorted(LANGUES, key=lambda k: cle_tri(exo(k)))

    def rangee(k, derniere):
        sous = f'<div class="l-exo">{esc(exo(k))}</div>' if exo(k) != endo(k) else ''
        coche = s_check(C['brand'], 17, 2.6) if k == langue else ''
        return (f'<div class="l-rang{" derniere" if derniere else ""}"><div class="l-noms"><div class="l-endo">{esc(endo(k))}</div>{sous}</div>{coche}</div>')

    def section(titre, ks):
        return (f'<div class="l-titre">{esc(titre)}</div><div class="l-groupe">'
                + ''.join(rangee(k, i == len(ks) - 1) for i, k in enumerate(ks)) + '</div>')

    return f"""
<div class="feuille a-monte">
  <div class="poignee"></div>
  <div class="l-liste">{section(c['suggested_langs'], suggerees)}{section(c['all_langs'], toutes[:12])}</div>
</div>"""


CSS_LANGUES = """
.feuille{position:absolute;top:64px;left:0;right:0;bottom:0;background:#FFFFFF;border-radius:24px 24px 0 0;overflow:hidden}
.poignee{position:absolute;top:5px;left:50%;margin-left:-18px;width:36px;height:5px;border-radius:2.5px;background:rgba(60,60,67,.3)}
.l-liste{padding-top:24px}
.l-titre{padding:0 36px 7px;font-size:13px;line-height:18px;color:rgba(60,60,67,.6);text-transform:uppercase}
.l-groupe{margin:0 16px 24px}
.l-rang{position:relative;min-height:44px;box-sizing:border-box;padding:8px 20px;display:flex;align-items:center;gap:12px}
.l-rang:not(.derniere)::after{content:"";position:absolute;left:20px;right:0;bottom:0;height:.33px;background:rgba(60,60,67,.29)}
.l-noms{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
.l-endo{font-size:17px;line-height:22px;color:#000}
.l-exo{font-size:15px;line-height:20px;color:rgba(60,60,67,.6)}
"""


# =============================================================================== la fabrique

def ecrire(langue, n, corps, css, fond, sens=True):
    os.makedirs(os.path.join(ICI, 'ecrans', langue), exist_ok=True)
    open(os.path.join(ICI, 'ecrans', langue, f'{n}.html'), 'w', encoding='utf-8').write(page(langue, corps, css, fond, sens))
    print(langue, n)


def construire(langue):
    c = chaines(langue)
    ecrire(langue, '01', ecran_camera(langue, c) + etat('#FFFFFF'), CSS_CAMERA, '#000000')
    ecrire(langue, '10', ecran_langues(langue, c) + etat('#FFFFFF'), CSS_LANGUES, '#000000')
    menu = resultat(langue, 'menu')
    if menu and menu['type'] == 'MENU':
        o = menu['obj']
        ecrire(langue, '02', ecran_menu(langue, c, o) + etat(C['textPrimary']), CSS_MENU, '#FFFFFF')
        corps, _ = ecran_phrase(langue, c, o)
        ecrire(langue, '03', corps + etat(C['textPrimary']), CSS_SOCLE, '#FFFFFF')
        ecrire(langue, '09', ecran_staff(langue, c, o) + etat(C['textPrimary']), CSS_MENU + CSS_SOCLE + CSS_STAFF, '#FFFFFF')
    else:
        print(langue, ': pas de résultat MENU, 02/03/09 sautés')
    ticket = resultat(langue, 'ticket')
    if ticket and ticket['type'] == 'RECEIPT':
        ecrire(langue, '05', ecran_ticket(langue, c, ticket['obj']) + etat(C['textPrimary']), CSS_TICKET, C['background'])
    else:
        print(langue, ': pas de résultat RECEIPT, 05 sauté')
    for n, nom, attendu, photo, fabrique in [('06', 'panneau', 'SIGN', 'panneau.jpg', blocs_lecture),
                                             ('07', 'produit', 'PRODUCT', 'produit.jpg', blocs_produit),
                                             ('08', 'appareil', 'DEVICE', 'appareil.jpg', blocs_appareil)]:
        r = resultat(langue, nom)
        if not r or r['type'] != attendu:
            print(langue, n, ': résultat absent ou type', r and r['type'], 'au lieu de', attendu); continue
        ecrire(langue, n, ecran_flux(langue, c, photo, fabrique(r['obj'], c)) + etat(C['textPrimary']), CSS_FLUX, '#FFFFFF')


if __name__ == '__main__':
    langues = sys.argv[1:] or sorted(d for d in os.listdir(RESULTATS) if os.path.isdir(os.path.join(RESULTATS, d)))
    for L in langues:
        construire(L)
