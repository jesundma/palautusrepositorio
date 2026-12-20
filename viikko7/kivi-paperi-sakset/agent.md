# Katselmointi: kivi-paperi-sakset

Katselmoinnissa käytettiin ohjetta [katselmointi.prompt.md](../../.github/prompts/katselmointi.prompt.md). Katselmointi tehtiin koko valitulle projektille, ei vain muutoksille. Projektin tiedostoja ei muutettu katselmoinnin aikana.

**Testit:** 16 Python-testiä ja 16 Robot-testiä läpäisi.

## Koodin laatu

1. **Tekoäly voi valita väärän vastasiirron.** [tekoaly_parannettu.py:43](src/tekoaly_parannettu.py) käyttää `or`-vertailua suurimman määrän tunnistamiseen. Esimerkiksi siirtohistorialla `sksss` sakset ovat yleisin jatkosiirto, mutta tekoäly valitsee paperin. **Korjaus:** vertaa kutakin määrää molempiin muihin ja määrittele tasatilanteen käyttäytyminen.
2. **Samanaikaiset pyynnöt voivat jatkaa päättynyttä peliä.** [web.py:35](src/web.py) tarkistaa päättymisen ennen tilan päivittämistä ilman lukitusta. Rinnakkaistestissä tilanteesta 2–0 hyväksyttiin kaksi siirtoa ja lopputulokseksi tuli 4–0. **Korjaus:** suojaa saman pelin tarkistus ja päivitys yhteisellä lukolla.

## Testien kattavuus ja laatu

Voittoehdot ja tasapeliraja on testattu molemmissa käyttöliittymissä. Puutteita kuitenkin on:

- [tekoaly_parannettu.robot:25](tests/tekoaly_parannettu.robot): lisää testi, jossa kaikkia jatkosiirtoja esiintyy mutta yksi on muita yleisempi. Nykyiset testit eivät paljasta yllä mainittua vertailuvirhettä.
- [test_web.py:100](tests/test_web.py): lisää HTTP-tason testit virheellisille JSON-arvotyypeille sekä samanaikaisille siirroille.

## Tietoturva

- **Virheellinen arvotyyppi katkaisee pyynnön hallitun virhevastaamisen sijaan.** [web.py:26 ja 39](src/web.py) käyttävät joukkoon kuulumisen tarkistusta myös listoille; tuloksena on käsittelemätön `TypeError`. **Korjaus:** tarkista kenttien tyypit ennen arvojen validointia ja palauta HTTP 400.
- **Pelit kertyvät muistiin rajatta.** [web.py:17 ja 117](src/web.py): vanhoja pelejä ei poisteta. **Korjaus:** rajaa pelien määrä tai poista vanhentuneet pelit.

Palvelin kuuntelee oletuksena vain paikallisosoitetta; tämä rajoittaa altistumista.

## Dokumentaatio

Projektista puuttuu README. [pyproject.toml](pyproject.toml) ei kerro, miten komentorivi- ja selainversio tai testit käynnistetään. **Korjaus:** lisää README, jossa ovat asennus-, käynnistys- ja testausohjeet sekä pelisäännöt.

## Riippuvuudet

[pyproject.toml:6](pyproject.toml) ei ilmoita testien käyttämiä Robot Framework- ja SeleniumLibrary-riippuvuuksia. Testien asentaminen puhtaaseen ympäristöön ei siksi ole toistettavasti määritelty. **Korjaus:** lisää testiriippuvuudet kehitysriippuvuuksiin ja dokumentoi selaimen vaatimukset. Riippuvuuksille ei tehty erillistä CVE-skannausta.

## Suunnitteluperiaatteet

Yhteinen voittologiikka vähentää käyttöliittymien sääntöjen eriytymistä. Sen sijaan selainkerros käyttää peliluokan yksityisiä metodeja ja ohjaa globaalin `stdout`-virran uudelleen kohdassa [web.py:48](src/web.py). Tämä kytkee selainversion komentorivitulostukseen ja on ongelmallista säikeistetyssä palvelimessa. **Korjaus:** tarjoa pelilogiikalle julkinen, tulostuksesta riippumaton rajapinta. Arvioinnissa käytettiin [kurssimateriaalin kerrosarkkitehtuurin ja riippumattomuuden periaatteita](https://ohjelmistotuotanto-hy.github.io/osa4/).

## Läpikäydyt tiedostot

**Lähdekoodi ja käyttöliittymä:**

- [index.py](src/index.py)
- [kivi_paperi_sakset.py](src/kivi_paperi_sakset.py)
- [kps_parempi_tekoaly.py](src/kps_parempi_tekoaly.py)
- [kps_pelaaja_vs_pelaaja.py](src/kps_pelaaja_vs_pelaaja.py)
- [kps_tekoaly.py](src/kps_tekoaly.py)
- [pelitehdas.py](src/pelitehdas.py)
- [tekoaly.py](src/tekoaly.py)
- [tekoaly_parannettu.py](src/tekoaly_parannettu.py)
- [tuomari.py](src/tuomari.py)
- [web.py](src/web.py)
- [app.js](src/static/app.js)
- [index.html](src/static/index.html)
- [style.css](src/static/style.css)

**Testit:**

- [test_pelit.py](tests/test_pelit.py)
- [test_web.py](tests/test_web.py)
- [tekoaly_parannettu.robot](tests/tekoaly_parannettu.robot)
- [web_ui.robot](tests/web_ui.robot)

**Asetukset:**

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [.python-version](.python-version)
- [.gitignore](.gitignore)
- [copilot-instructions.md](.github/copilot-instructions.md)

Agentti päätyi toimivaan ratkaisuun hyvin pienellä ohjauksella, tehtävän vaiheistetun toteutuksen noudattaminen teki 
helpoksi agentin ohjaamisen. Tässä ja muissa aiemmissakin tekoälyä käyttävissä tehtävissä minulla on ollut käytössäni maksullinen Copilot Pro. Käsittääkseni ainut ero pitäisi olla vain käytettävien AI- krediittien (tokeneiden) määrä ja samat mallit ovat myös esimerkiksi ilmaisversiossa ja Student- versiossa. Minulla on kuitenkin tunne, että olen eri tekoälytehtäviä onnistunut ratkaisemaan hyvin suoraviivaisesti. En ole joutunut muuttamaan agentin tuottamaa koodia käytännössä yhtään.

Agentti teki hyvä testit ohjeistuksen perusteella. Yksi testi osoittautui mielenkiintoiseksi, koska sen perusteella vaikuttaisi parannetun tekoälyn älyn olevan toiminnaltaan erilainen kuin sen kuvaus. En muuttanut koodia, mutta olisin
tässä samaa mieltä agentin esittämän kanssa:

    Kun viimeistä siirtoa ovat aiemmin seuranneet kivi 2, paperi 1 ja sakset 3 kertaa, metodin pitäisi valita kivi. Ehto k > p or k > s kuitenkin toteutuu, koska 2 > 1, ja metodi valitsee paperin. Se ei siis aina valitse vastasiirtoa yleisimmälle jatkosiirrolle.

Ehto pitäisi olla k > p AND k > s, jotta ehto toteutuisi oikein.

Katselmoinnissa annettiin osa 4 verkko-osoite ja ohjeistettiin tarkistamaan suunnitteluperiaatteet sieltä. Katselmoinnissa ei tullut esille varsinaisia rakennekysymyksiä, mutta asiaa erikseen kysymällä sain tämän vastaukseksi:

    Syy erilliseen kierroskäsittelyyn on se, että komentoriviversio pelaa koko pelin input-silmukassa, kun taas selain lähettää yhden kierroksen kerrallaan HTTP-pyyntönä. Toteutus ei silti ole ihanteellinen: yhteinen kierroslogiikka kannattaisi erottaa käyttöliittymistä, jotta molemmat käyttäisivät samaa koodia.

Eli rakenteessa olisi ollut parantamista, mutta se ei katselmoinnissa ainakaan käytetyllä syötteellä noussut esiin.

Itse tehtävän muutoksen tekeminen oli helppoa, kun koodia tutkimalla löysi logiikasta oikeat kohdat muutoksia varten. 

Katselmointi oli hyödyllinen, mutta osoitti koodin vähintäänkin silmäilyn tarpeellisuuden. Katselmoinnilla ja koodin tuntemuksella pystyin sitten tarkemmin etsimään mahdollisia puutteita.


