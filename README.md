# Gradiart kujundusnäidised → https://naidis.gradiart.eu

Each sample is a folder `sait/<id>/` (id = short name from the firm's domain, e.g. `onk-trans`):

- `uus/index.html` — the redesigned home page (concept banner, `noindex`, no forms, real firm data only). Images it uses sit next to it (`uus/pilt-1.jpg`, `uus/pilt-2.jpg`).
- `info.json` — data for the comparison page: id, firma, url, domeen, kuupaev (dd.mm.yyyy), keel (et|ru), kontakt, muutused [{enne_et, enne_ru, uus_et, uus_ru}], optional hinnad, pildid [{fail: "uus/pilt-1.jpg", url: "<generated image URL>"}].
- `index.html` — comparison page «как сейчас / что предлагаем», built with `python3 mall/tee.py sait/<id>`. Never edit by hand.

On every push to `main`, the GitHub Action downloads the images from `pildid[].url` (converted to JPEG), takes screenshots of the firm's current site (`enne-arvuti.jpg`, `enne-telefon.jpg`) and of the sample (`uus-arvuti.jpg`, `uus-telefon.jpg`), commits them back and publishes `sait/` to GitHub Pages. Takes 2–4 minutes.

Live addresses: comparison `https://naidis.gradiart.eu/<id>/` (Russian: add `#ru`), sample `https://naidis.gradiart.eu/<id>/uus/`.

Rules: Gradiart is spelled «Gradiart». No invented reviews, prices, numbers or awards. Prices only from gradiart.eu (one-page two-language site from 290 €, WordPress site from 690 €).
