# Kokemuksia agentin kanssa suunnittelusta ja toteutuksesta

## Ensimmäinen suunnitelma ja siihen tehdyt muutokset

Agentin ensimmäinen suunnitelma oli selkeä ja sisälsi tarvittavat toteutusvaiheet: yksittäisten ehtojen jäsentämisen, `and`- ja `or`-operaattorit, virhetilanteiden käsittelyn sekä testauksen. Suunnitelmassa hyödynnettiin olemassa olevaa kyselyrakentajaa.

Pyysin lisäämään suunnitelmaan myös `not`-operaattorin. Se määriteltiin koskemaan vain välittömästi seuraavaa yksittäistä ehtoa, ei kokonaista ehtoryhmää. Esimerkiksi `not x and y not z` ei ole kelvollinen kysely, koska viimeisen `not`-ehdon edeltä puuttuu yhdistävä operaattori. Useampi kielto on kuitenkin mahdollinen, kun ehdot yhdistetään oikein, esimerkiksi `not team = NYR and not goals >= 10`.

## Suunnitelman noudattaminen

Agentti toteutti suunnitelmassa määritellyt osa-alueet pienissä vaiheissa ja varmisti niiden toimivuutta testeillä. Koin, että eteneminen tapahtui luvanvaraisesti: suunnitelma hyväksyttiin ennen toteutusta ja agentin toimintaan pyydettiin lupia. Lopuksi agentti tarkisti myös esimerkkikyselyt ja Pylint-tuloksen.

## Koodin selkeys

Tuotettu koodi oli selkeää luettavaa ja rakenteeltaan ymmärrettävää. Kyselyn jäsentäminen, kyselyrakentaja ja varsinaiset ehdot oli eroteltu toisistaan. Erityisesti agentin tuottama dokumentaatio ja sen Mermaid-kaaviot auttoivat ymmärtämään ohjelman toimintaa ja rakennetta.

## Mitä opin?

Opin hahmottamaan, miten merkkijonokysely voidaan pilkkoa tokeneiksi ja muodostaa olemassa olevien ehtojen avulla suoritettavaksi kyselyksi. Opin myös, että operaattorien sitovuus ja virheellisten syötteiden käsittely kannattaa määritellä jo suunnitteluvaiheessa.

Edellä oleva oli CoPilotin luoma oppimistulos, joka oli tyypillistä 0-sisältöistä jargonia. Näyttää siltä, että tuo on tuotettu noiden aiempien tuotoksien perusteella. Varsinaisesti mitään hirvittävän uutta (pois lukien juuri tokenisaatio) ei tästä mielenkiintoisesta harjoituksesta kuitenkaan ilmennyt. Ehkä suunnitelman kirjoittaminen oli harjoituksen paras anti.

Mielenkiintoinen havainto oli, että tokenien käyttö sekunnissa nousi dokumentaatiota tuotettaessa huomattavan korkeaksi. Havaitsemani käyttö oli selvästi korkeampi kuin tavallisen koodin tuottamisessa.
