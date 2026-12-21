#!/usr/bin/env python3
"""Ehitab võrdluslehe sait/<id>/index.html failist sait/<id>/info.json.

Kasutus: python3 mall/tee.py sait/<id>

Kaks juhtumit:
- firmal on koduleht (url, domeen) — vasakul ekraanipildid praegusest lehest;
- firmal kodulehte pole ("ilma_saidita": true) — vasakul kaart «Kodulehte pole»
  (praegu_et / praegu_ru — mida klient praegu näeb; kaart — avalik https-link firma
  kaardile, nt Google'i kaart või Facebooki leht; kaart_nimi_et / kaart_nimi_ru — selle nimi).
"""
import html, json, pathlib, sys

NOUTUD = ["id", "firma", "kuupaev", "muutused", "kontakt"]
NOUTUD_SAIDIGA = ["url", "domeen"]
# Hinnad nagu https://gradiart.eu/hinnad/ (muuda siin, kui saidi hinnad muutuvad)
HINNAD = [
    {"et": "Koduleht ühel lehel, 1 keel", "ru": "Сайт на одной странице, 1 язык", "hind_et": "alates 390 €", "hind_ru": "от 390 €"},
    {"et": "Koduleht kuni 4 lehega, 1 keel", "ru": "Сайт до 4 страниц, 1 язык", "hind_et": "alates 690 €", "hind_ru": "от 690 €"},
    {"et": "Iga lisakeel", "ru": "Каждый дополнительный язык", "hind_et": "+140 €", "hind_ru": "+140 €"},
]
NOSITE_CSS = (
    ".nosite{display:grid;align-content:center;gap:14px;aspect-ratio:1280/800;padding:34px;background:#fff;"
    "border:1.5px dashed #cfc7e2;border-radius:18px;color:var(--steel);box-shadow:0 24px 60px #0a061a40}\n"
    ".nosite strong{font:500 clamp(26px,2.8vw,36px)/1.12 Spectral,Georgia,serif;color:var(--ink)}\n"
    ".nosite ul{margin:0;padding-left:20px;display:grid;gap:6px}\n"
    ".nosite a{color:var(--violet);font-weight:600}\n"
    ".phone .nosite{aspect-ratio:390/844;border-radius:34px;padding:22px;font-size:15px}\n"
    "@media(max-width:820px){.phone .nosite{border-radius:24px;padding:14px;font-size:13px;gap:8px}.phone .nosite strong{font-size:20px}}\n"
)


def e(s):
    return html.escape(str(s), quote=True)


def kaks(et, ru):
    return f'<span class="et">{e(et)}</span><span class="ru">{e(ru)}</span>'


MISS = ('<span class="miss"><span><span class="et">Ekraanipilt valmib mõne minuti jooksul.</span>'
        '<span class="ru">Снимок экрана появится через несколько минут.</span></span></span>')
UUS_POOL = ('<div class="side new"><h2><span class="et">Meie ettepanek</span><span class="ru">Наше предложение</span> <small>Gradiart</small></h2>\n'
            '<a class="frame halo" id="openNew2" href="uus/"><span class="inner"><span class="bar"><i></i><i></i><i></i></span>'
            '<img class="shot" data-pc="uus-arvuti.jpg" data-phone="uus-telefon.jpg" src="uus-arvuti.jpg" alt="">' + MISS + '</span>'
            '<span class="open"><span class="et">Ava uus kujundus</span><span class="ru">Открыть</span></span></a></div>')
LIUGUR = ('<div class="ba halo" id="ba"><div class="ba-in"><span class="bar"><i></i><i></i><i></i></span><div class="ba-stage">'
          '<img class="shot" data-pc="uus-arvuti.jpg" data-phone="uus-telefon.jpg" src="uus-arvuti.jpg" alt="" draggable="false">'
          '<div class="ba-old"><img class="shot" data-pc="enne-arvuti.jpg" data-phone="enne-telefon.jpg" src="enne-arvuti.jpg" alt="" draggable="false"></div>'
          '<span class="ba-tag l"><span class="et">Praegu</span><span class="ru">Сейчас</span></span>'
          '<span class="ba-tag r"><span class="et">Meie ettepanek</span><span class="ru">Наше предложение</span></span>'
          '<span class="ba-line" aria-hidden="true"><span class="ba-knob"></span></span>'
          '<input class="ba-range" type="range" min="0" max="100" value="50" aria-label="Võrdle praegust ja uut kujundust" '
          'data-label-et="Võrdle praegust ja uut kujundust" data-label-ru="Сравнить нынешний и новый дизайн">' + MISS +
          '</div></div></div>\n'
          '<div class="ba-foot"><div class="seg" role="group" aria-label="Vaade"><button type="button" data-to="100">'
          '<span class="et">Praegu</span><span class="ru">Сейчас</span></button><button type="button" data-to="50">'
          '<span class="et">Võrdle</span><span class="ru">Сравнить</span></button><button type="button" data-to="0">'
          '<span class="et">Uus</span><span class="ru">Новый</span></button></div>'
          '<p class="src"><span class="et">Praegu: </span><span class="ru">Сейчас: </span><a href="%%URL%%" target="_blank" '
          'rel="noopener nofollow">%%DOMEEN%%</a>, %%KUUPAEV%%</p>'
          '<a class="btn main" id="openNew2" href="uus/"><span class="et">Ava uus kujundus</span><span class="ru">Открыть новый дизайн</span></a></div>')


def https(u):
    return u if isinstance(u, str) and u.startswith("https://") else ""


def main(kaust):
    k = pathlib.Path(kaust)
    info = json.loads((k / "info.json").read_text(encoding="utf-8"))
    nosite = info.get("ilma_saidita") is True
    puudu = [v for v in NOUTUD + ([] if nosite else NOUTUD_SAIDIGA) if not info.get(v)]
    if puudu:
        sys.exit("info.json: puudu " + ", ".join(puudu))
    if info["id"] != k.name:
        sys.exit("info.json: id peab olema sama mis kausta nimi")
    if not (k / "uus" / "index.html").exists():
        sys.exit("puudu uus/index.html (näidis)")
    read = []
    for m in info["muutused"]:
        uus = f'<div class="now"><span class="tag">{kaks("Uues versioonis", "В новой версии")}</span>{kaks(m["uus_et"], m["uus_ru"])}</div>'
        if m.get("enne_et"):
            was = f'<div class="was"><span class="tag">{kaks("Praegu", "Сейчас")}</span>{kaks(m["enne_et"], m["enne_ru"])}</div>'
            read.append(f'<li class="chg">{was}{uus}</li>')
        else:
            read.append(f'<li class="chg solo"><div class="was"></div>{uus}</li>')
    hinnad = "\n".join(
        f'<div class="price"><p>{kaks(h["et"], h["ru"])}</p><strong>{kaks(h["hind_et"], h["hind_ru"])}</strong></div>'
        for h in info.get("hinnad") or HINNAD
    )
    firma = info["firma"]
    if nosite:
        kaart = https(info.get("kaart"))
        nimi_et = info.get("kaart_nimi_et") or info.get("kaart_nimi") or ""
        nimi_ru = info.get("kaart_nimi_ru") or nimi_et
        allikas = f", {kaks(nimi_et, nimi_ru)}" if nimi_et else ""
        lead = ('<p class="lead"><span class="et">Märkasime, et teil pole veel oma kodulehte. Tegime omal algatusel näidise, '
                'kuidas teie koduleht võiks välja näha. Allpool on võrdlus: kuidas on praegu ja mida pakume.</span>'
                '<span class="ru">Мы заметили, что у вас пока нет своего сайта, и по своей инициативе сделали пример, '
                'каким он мог бы быть. Ниже сравнение: как сейчас и что мы предлагаем.</span></p>')
        punktid = "".join(f"<li>{kaks(a, b)}</li>" for a, b in zip(info.get("praegu_et") or [], info.get("praegu_ru") or []))
        link = (f'<a href="{e(kaart)}" target="_blank" rel="noopener nofollow">'
                f'{kaks("Vaata, mida klient praegu näeb", "Посмотреть, что клиент видит сейчас")}</a>') if kaart else ""
        praegu = (f'<div class="side old"><h2><span class="et">Praegu</span><span class="ru">Сейчас</span> '
                  f'<small>{e(info["kuupaev"])}{allikas}</small></h2>\n'
                  f'<div class="nosite"><strong>{kaks("Oma kodulehte pole", "Своего сайта нет")}</strong>'
                  + (f"<ul>{punktid}</ul>" if punktid else "") + link + '</div></div>')
        vordlus = '<div class="pair">' + praegu + '\n' + UUS_POOL + '</div>'
        allikas_et = f"Praegune olukord on kirjeldatud avalike andmete põhjal {e(info['kuupaev'])}."
        allikas_ru = f"Нынешнее положение описано по открытым данным на {e(info['kuupaev'])}."
        extra_css = NOSITE_CSS
    else:
        lead = ('<p class="lead"><span class="et">Vaatasime teie praegust kodulehte %%DOMEEN%% ja tegime omal algatusel uue avalehe näidise. '
                'Allpool näete, kuidas on praegu ja mida pakume.</span><span class="ru">Мы посмотрели ваш сайт %%DOMEEN%% и по своей '
                'инициативе сделали пример новой главной страницы. Ниже видно, как сейчас и что мы предлагаем.</span></p>')
        praegu = ('<div class="side old"><h2><span class="et">Praegu</span><span class="ru">Сейчас</span> <small>%%DOMEEN%%, %%KUUPAEV%%</small></h2>\n'
                  '<a class="frame" href="%%URL%%" target="_blank" rel="noopener nofollow"><span class="bar"><i></i><i></i><i></i></span>'
                  '<img class="shot" data-pc="enne-arvuti.jpg" data-phone="enne-telefon.jpg" src="enne-arvuti.jpg" alt="">'
                  '<span class="miss"><span><span class="et">Ekraanipilt valmib mõne minuti jooksul.</span><span class="ru">Снимок экрана появится '
                  'через несколько минут.</span></span></span></a></div>')
        vordlus = LIUGUR
        allikas_et = "Praeguse kodulehe ekraanipilt on tehtud %%KUUPAEV%%."
        allikas_ru = "Снимок нынешнего сайта сделан %%KUUPAEV%%."
        extra_css = ""
    t = (pathlib.Path(__file__).parent / "vordlus.html").read_text(encoding="utf-8")
    # first the blocks that themselves hold placeholders, then the plain fields
    for a, b in {"%%LEAD%%": lead, "%%VORDLUS%%": vordlus, "%%PRAEGU%%": praegu, "%%ALLIKAS_ET%%": allikas_et,
                 "%%ALLIKAS_RU%%": allikas_ru, "%%EXTRA_CSS%%": extra_css}.items():
        t = t.replace(a, b)
    asendus = {
        "%%KEEL%%": "ru" if info.get("keel") == "ru" else "et",
        "%%FIRMA%%": e(firma),
        "%%DOMEEN%%": e(info.get("domeen") or ""),
        "%%URL%%": e(info.get("url") or ""),
        "%%KUUPAEV%%": e(info["kuupaev"]),
        "%%KONTAKT%%": e(info["kontakt"]),
        "%%MUUTUSED%%": "\n".join(read),
        "%%HINNAD%%": hinnad,
        "%%SUBJ_ET%%": json.dumps(f"Näidis: {firma}", ensure_ascii=False).replace("<", "\\u003c"),
        "%%SUBJ_RU%%": json.dumps(f"Пример: {firma}", ensure_ascii=False).replace("<", "\\u003c"),
    }
    for a, b in asendus.items():
        t = t.replace(a, b)
    if "%%" in t:
        sys.exit("mallis jäi asendamata väli")
    (k / "index.html").write_text(t, encoding="utf-8")
    print("valmis:", k / "index.html")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
