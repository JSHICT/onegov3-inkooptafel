# Metingen

`voorstellen-meting.json` is de meting achter de zin in de README over AI-plek A: het model stelde 18
antwoorden voor, 17 gelijk aan onze testaankoop, 1 fout, bij 54 vragen geen voorstel, samen 0,41 Wh
en 0,033 g CO₂. Per testaankoop staan erin: de omschrijving uit de case, elke vraag met het voorstel,
het citaat en het antwoord in de testaankoop, en de impact van de aanroep (tijd, tokens, energie en
CO₂ volgens GreenPT).

- Gemeten op 9 december 2026 (opdracht 43), met `deepseek-v4.1-flash-1017` via GreenPT, temperatuur 0,
  één aanroep per testaankoop, met alleen de omschrijving en niets al beantwoord.
- "Gelijk" betekent gelijk aan wat het team in `cases/*.yaml` invulde, niet aan een echte inkoper.
- Er staan alleen omschrijvingen van onze eigen testcases in, geen tekst van een echte inkoper, en geen
  sleutel. De ruwe logboeken blijven lokaal (`logboek/` staat in `.gitignore`).
- Opnieuw meten kost een GreenPT-sleutel. Met dezelfde tekst en temperatuur 0 kwamen er bij een tweede
  aanroep toch twee andere voorstellen uit; een nieuwe meting kan dus iets anders geven.
