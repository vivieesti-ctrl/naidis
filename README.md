# Gradiart kujundusnäidised → https://naidis.gradiart.eu

Each sample is a folder `sait/<id>/` (id = short name from the firm's domain, e.g. `onk-trans`):

- `uus/index.html` — the redesigned home page (concept banner, `noindex`, no forms, real firm data only). Images it uses sit next to it (`uus/pilt-1.jpg`, `uus/pilt-2.jpg`).
- `info.json` — data for the comparison page: id, firma, url, domeen, kuupaev (dd.mm.yyyy), keel (et|ru), kontakt, muutused [{enne_et, enne_ru, uus_et, uus_ru}], optional hinnad, pildid [{fail: "uus/pilt-1.jpg", url: "<generated image URL>"}].
- Firm WITHOUT a website: in `info.json` set `"ilma_saidita": true` and leave out `url`/`domeen`. Add `praegu_et`/`praegu_ru` (short list: what a customer finds now, e.g. only a Google card, no menu, no prices), optional `kaart` (public https link to the firm's card: Google Maps, Facebook page) and `kaart_nimi_et`/`kaart_nimi_ru` (e.g. "Google'i kaart"/"Карточка Google"). The left side then shows «Своего сайта нет» instead of screenshots. Build the sample only from public card data (name, address, hours, phone, category); never invent menus, prices, reviews or photos of the real place.
- Optional hero video (ONLY when the owner ordered it for this lead in «Кабинет агентов»): `"video": {"fail": "uus/video.mp4", "url": "<generated video URL>"}`. In `uus/index.html` use `<video autoplay muted loop playsinline poster="pilt-1.jpg" src="video.mp4"></video>` so the image shows until the video loads. The Action downloads it (max 40 MB), removes the sound, compresses it to 1280 px H.264 and re-takes the sample screenshots.
- `index.html` — comparison page «как сейчас / что предлагаем», built with `python3 mall/tee.py sait/<id>`. Never edit by hand.

On every push to `main`, the GitHub Action downloads the images from `pildid[].url` (converted to JPEG), takes screenshots of the firm's current site (`enne-arvuti.jpg`, `enne-telefon.jpg`) and of the sample (`uus-arvuti.jpg`, `uus-telefon.jpg`), commits them back and publishes `sait/` to GitHub Pages. Takes 2–4 minutes.

Live addresses: comparison `https://naidis.gradiart.eu/<id>/` (Russian: add `#ru`), sample `https://naidis.gradiart.eu/<id>/uus/`.

Rules: Gradiart is spelled «Gradiart». No invented reviews, prices, numbers or awards. Prices only from https://gradiart.eu/hinnad/: one-page site from 390 € (1 language), company site up to 4 pages from 690 € (1 language), each extra language +140 €. Never write 290 €.
