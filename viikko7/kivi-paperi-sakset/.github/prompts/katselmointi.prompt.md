katselmointi kohdistuu koko projektiin, eikä sitä saa rajata git diffiin eli viimeisimpiin muutoksiin
agentti muodostaa ensin luettelon projektin kaikista lähdekoodi- ja testitiedostoista ja käy jokaisen läpi
agentti tekee katselmoinnin itse, eikä delegoi sitä aliagentille
agentti ei muuta tiedostoja katselmoinnin aikana
jokainen näkökulma käsitellään omassa osiossaan, ja jos jostain näkökulmasta ei löydy huomautettavaa, se kerrotaan perusteluineen
jokaisesta löydöksestä kerrotaan tiedosto ja rivit sekä korjausehdotus
raportin lopussa luetellaan kaikki läpikäydyt tiedostot
vahvista, että tätä tiedostoa ollaan käytetty katselmoinnin aikana


läpikäydään projektin testien kattavuus ja laatu
läpikäydään projektin tietoturva, esim. onko sovellus käynnistetty debug=True-asetuksella, onko koodissa kovakoodattuja salaisuuksia ja validoidaanko käyttäjän syöte
läpikäydään projektin koodin laatu, esim. onko koodi selkeää, ylläpidettävää ja noudattaako se hyviä käytäntöjä
läpikäydään projektin dokumentaatio, esim. onko README-tiedosto ajan tasalla ja sisältää tarvittavat ohjeet projektin käyttämiseen ja kehittämiseen
läpikäydään projektin riippuvuudet, esim. onko käytetty turvallisia ja ajantasaisia kirjastoja ja onko riippuvuudet dokumentoitu
projektin suunnitteluperiaatteiden läpikäynnissä käytetään https://ohjelmistotuotanto-hy.github.io/osa4/ -sivuston ohjeita ja periaatteita, esim. modulaarisuus, riippuvuuksien hallinta ja testattavuus