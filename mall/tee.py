#!/usr/bin/env python3
"""Ehitab võrdluslehe sait/<id>/index.html failist sait/<id>/info.json.

Kasutus: python3 mall/tee.py sait/<id>
"""
import html, json, pathlib, sys

NOUTUD = ["id", "firma", "url", "domeen", "kuupaev", "muutused", "kontakt"]
HINNAD = [
    {"et": "Ühelehekülgne koduleht kahes keeles", "ru": "Одностраничный сайт на двух языках", "hind_et": "alates 290 €", "hind_ru": "от 290 €"},
    {"et": "WordPressi koduleht", "ru": "Сайт на WordPress", "hind_et": "alates 690 €", "hind_ru": "от 690 €"},
]


def e(s):
    return html.escape(str(s), quote=True)


def kaks(et, ru):
    return f'<span class="et">{e(et)}</span><span class="ru">{e(ru)}</span>'


def main(kaust):
    k = pathlib.Path(kaust)
    info = json.loads((k / "info.json").read_text(encoding="utf-8"))
    puudu = [v for v in NOUTUD if not info.get(v)]
    if puudu:
        sys.exit("info.json: puudu " + ", ".join(puudu))
    if info["id"] != k.name:
        sys.exit("info.json: id peab olema sama mis kausta nimi")
    if not (k / "uus" / "index.html").exists():
        sys.exit("puudu uus/index.html (näidis)")
    read = []
    for m in info["muutused"]:
        uus = f'<div class="now"><b>{kaks("Uues versioonis", "В новой версии")}</b>{kaks(m["uus_et"], m["uus_ru"])}</div>'
        if m.get("enne_et"):
            was = f'<div class="was"><b>{kaks("Praegu", "Сейчас")}</b>{kaks(m["enne_et"], m["enne_ru"])}</div>'
            read.append(f'<div class="row">{was}{uus}</div>')
        else:
            read.append(f'<div class="row solo">{uus}</div>')
    hinnad = "\n".join(
        f'<div class="price"><p>{kaks(h["et"], h["ru"])}</p><strong>{kaks(h["hind_et"], h["hind_ru"])}</strong></div>'
        for h in info.get("hinnad") or HINNAD
    )
    firma = info["firma"]
    t = (pathlib.Path(__file__).parent / "vordlus.html").read_text(encoding="utf-8")
    asendus = {
        "%%KEEL%%": "ru" if info.get("keel") == "ru" else "et",
        "%%FIRMA%%": e(firma),
        "%%DOMEEN%%": e(info["domeen"]),
        "%%URL%%": e(info["url"]),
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
