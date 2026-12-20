---
name: ui-testaus
description: 'Testaa sovelluksen web-käyttöliittymän selaimella. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan käyttöliittymä.'
---
1. Käynnistä sovellus komennolla uv run src/web.py
2. Varmista, että Playwright MCP on asennettu ja konfiguroitu oikein, mcp.json-tiedosto on olemassa ja sisältää oikeat asetukset
3. Siirry selaimella osoitteeseen http://127.0.0.1:8000
4. Testaus tehdään selaimella Playwright MCP:n avulla
5. Tehdessäsi testausta et tarvitse erillistä lupaa jokaiselle työkalun käytölle Playwright MCP:ssä
6. Tehdessäsi käyttöliittymätestausta voit tehdä muistiinpanoja havaitsemistasi ongelmista ja havainnoista
7. Muistiinpanot voidaan liittää testausraporttiin tai tallentaa erilliseen tiedostoon
8. Kaikki pelimoodit ja tilanteet testataan, esim. pelin päättyminen kahden voiton johtoon ja virheellinen syöte
9. Tulokset raportoidaan listana testatuista tilanteista ja niiden lopputuloksista