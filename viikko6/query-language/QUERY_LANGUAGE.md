# Kyselykieli

Tämä dokumentti kuvaa projektissa toteutetun kyselykielen (`src/query_parser.py`) ja sen käyttämän matcher-rakenteen. Syntaksi on rajattu pelaajien joukkueen ja tilastojen vertailuun; se ei ole yleiskäyttöinen hakukieli.

## Syntaksi

Kyselyssä voi yhdistää joukkue- ja tilastoehtoja seuraavalla kieliopilla:

```text
kysely       := tai-ehto
tai-ehto     := ja-ehto ("or" ja-ehto)*
ja-ehto      := ehto ("and" ehto)*
ehto         := ["not"] perusehto
perusehto    := "team" "=" joukkue
              | kenttä vertailu kokonaisluku
kenttä       := "goals" | "assists" | "points"
vertailu     := ">=" | "<"
```

Avainsanat ja kentät ovat pieniä kirjaimia ja kirjainkoon suhteen merkitseviä. Välilyöntiä ei tarvita operaattorien ympärille, mutta välilyönnit, rivinvaihdot ja tabulaattorit hyväksytään niiden välissä ja kyselyn alussa tai lopussa.

Joukkuearvo alkaa ASCII-kirjaimella ja voi jatkua ASCII-kirjaimilla tai numeroilla, esimerkiksi `NYR` tai `NHL2025`. Se ei voi olla täsmälleen `and`, `or` tai `not`. Kokonaisluku voi olla etumerkillinen, esimerkiksi `-2`, `0` tai `+10`. Desimaalilukuja ei tueta.

Tuettuja ehtoja:

| Ehto | Merkitys |
|---|---|
| `team = NYR` | Pelaajan joukkue on täsmälleen `NYR`. |
| `goals >= 10` | Maaleja on vähintään 10. |
| `assists < 5` | Syöttöjä on alle 5. |
| `points >= 50` | Pisteitä on vähintään 50. |
| `not team = BOS` | Pelaajan joukkue ei ole `BOS`. |

`points` on pelaajan maalien ja syöttöjen summa. Joukkuevertailu on täsmällinen merkkijonovertailu.

## Operaattorien sitovuus

Sitovuus vahvimmasta heikoimpaan on:

1. `not` — negaa vain välittömästi seuraavan perusehdon.
2. `and` — yhdistää ehdot; kaikki yhdistetyt ehdot täytyy täyttää.
3. `or` — yhdistää vaihtoehtoiset kokonaiset `and`-ehdot.

Sulkeita ei tueta. Esimerkiksi:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

tarkoittaa:

```text
(team = PHI and assists >= 10 and goals < 10)
or
(team = EDM and points >= 50)
```

Vastaavasti `not team = NYR and goals >= 10` tarkoittaa `(not team = NYR) and goals >= 10`, ei ehtojen yhteistä negaatiota. Kyselyssä voi olla useita `or`-vaihtoehtoja, ja vaihtoehdon sisällä useita `and`-ehtoja.

## Esimerkkejä

Kaikki esimerkit käyttävät `parse`-funktiota, joka palauttaa pelaajalle testattavan matcherin:

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")
```

Tämä valitsee NYR:n pelaajat, joilla on vähintään 10 mutta alle 20 maalia. Rajat ovat siis poissulkevia `<`-ehdon ylärajassa.

Negaatio kohdistuu yhteen ehto-osaan:

```python
matcher = parse("not team = BOS and points >= 50")
```

Tämä valitsee vähintään 50 pistettä saaneet pelaajat, jotka eivät pelaa BOS:ssa.

Esimerkkiohjelman kysely:

```python
matcher = parse(
    "team = PHI and assists >= 10 and goals < 10 "
    "or team = EDM and points >= 50"
)
```

valitsee joko PHI:n pelaajat, joilla on vähintään 10 syöttöä ja alle 10 maalia, tai EDM:n pelaajat, joilla on vähintään 50 pistettä.

## Virhetilanteet ja rajaukset

Virheellinen kysely aiheuttaa `ValueError`-poikkeuksen. Esimerkiksi:

| Kysely | Syy |
|---|---|
| tyhjä kysely | Ehto puuttuu. |
| `unknown >= 10` | Tuntematon kenttä. |
| `goals = 10` tai `goals > 10` | Maalikentälle tuetaan vain `>=` ja `<`. Jälkimmäisessä `>` on myös virheellinen merkki. |
| `team >= 10` | Joukkue-ehto vaatii `=`-operaattorin ja joukkuearvon. |
| `goals >= ten` | Numeerinen ehto vaatii kokonaisluvun. |
| `goals >= 1.5` | Desimaalilukuja ei tueta. |
| `team = and` | `and` on varattu avainsana, ei joukkuearvo. |
| `team = NYR and` | `and`-operaattorin jälkeen puuttuu ehto. |
| `team = NYR team = EDM` | Ehtoja ei voi kirjoittaa peräkkäin ilman `and`- tai `or`-operaattoria. |
| `(team = NYR)` | Sulkeita ei tueta. |
| `not not team = NYR` | `not` hyväksytään vain yhden perusehdon edessä. |

Poikkeuksen viesti kertoo tyypillisesti puuttuvasta ehdosta, tuntemattomasta kentästä tai odottamattomasta tokenista. Tokenisoinnissa tunnistamattomasta merkistä ilmoitetaan sen sijainti alusta ja lopusta trimmatussa kyselymerkkijonossa.

## Toteutus ja tietovirta

`parse` tokenisoi tekstin ja jäsentää sen ensin `and`-ryhmiksi ja sitten `or`-vaihtoehdoiksi. Ehdot muunnetaan `QueryBuilder`-olioilla matcher-puuksi. `And`, `Or`, `Not` ja yksittäiset ehtomatcherit arvioivat pelaajan `test`-metodilla. `HasFewerThan` toteutetaan `HasAtLeast`-ehdon negaationa.

```mermaid
flowchart TD
    A["Kyselyteksti"] --> B["query_parser: tokenisointi"]
    B --> C["Jäsennys: ehdot, and-ryhmät, or-vaihtoehdot"]
    C --> D["QueryBuilder: matcher-puun muodostus"]
    D --> E["Matcher: test(pelaaja)"]
    F["PlayerReader: pelaajatiedoston luku"] --> G["Player-oliot"]
    G --> H["Statistics: pelaajalista"]
    E --> I["Statistics.matches"]
    H --> I
    I --> J["Täsmäävät pelaajat"]
```

Suoritettavassa `src/index.py`-esimerkissä `PlayerReader` lukee pelaajatiedoston, `Statistics` ottaa pelaajalistan talteen ja `parse` muodostaa kyselyä vastaavan matcher-puun. `Statistics.matches` suodattaa pelaajat matcherilla ja palauttaa tuloksen listana. Pelaajan `points`-ominaisuus laskee maalit ja syötöt yhteen.

Parserin sisäinen eteneminen:

```mermaid
flowchart LR
    A["parse(query)"] --> B["Tokenisoi"]
    B --> C["Jäsentää yhden and-ryhmän"]
    C --> D{"Seuraava token on or?"}
    D -- "kyllä" --> C
    D -- "ei" --> E["Tarkistaa, ettei tokeneita jää"]
    E --> F{"Yksi ryhmä vai monta?"}
    F -- "yksi" --> G["Palauttaa ryhmän matcher-puun"]
    F -- "monta" --> H["Yhdistää ryhmät Or-matcherilla"]
```

## Ohjelmallinen kyselyrakentaja

Tekstikyselyn lisäksi ehtoja voi muodostaa suoraan `QueryBuilder`-rajapinnalla. Rakentajan metodit palauttavat uuden rakentajan, joten aiempi rakentaja tai siitä tehty matcher ei muutu myöhemmistä ketjutuksista.

```python
from query_builder import QueryBuilder

query = QueryBuilder().plays_in("NYR").has_at_least(10, "goals")
matcher = query.has_fewer_than(20, "goals").build()
```

`plays_in`, `has_at_least` ja `has_fewer_than` lisäävät ehtoja, jotka yhdistyvät AND-operaatiolla. `one_of(*queries)` muodostaa OR-vaihtoehdot ja `not_(query)` negaa annetun rakentajan kyselyn. Tyhjän `QueryBuilder().build()`-matcher vastaa kaikkia pelaajia; `one_of()` ilman vaihtoehtoja ei vastaa yhtäkään.
