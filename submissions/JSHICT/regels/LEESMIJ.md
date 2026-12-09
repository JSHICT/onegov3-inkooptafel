# De regels lezen en aanpassen

In deze map staan alle beslissingen van de tool. De code in `../motor/` leest ze alleen; hij
beslist zelf niets. Wie een regel wil veranderen, past een van deze vier bestanden aan. Er komt
geen programmeur aan te pas, en er zit geen taalmodel in de beslissing.

| Bestand | Wat erin staat |
|---|---|
| `vlaggen.yaml` | De vragen aan de inkoper, en wanneer een vraag verschijnt |
| `voorwaarden.yaml` | Per eis: wanneer hij geldt, de reden als hij wegvalt, het citaat waarop dat rust, en wie hem moet regelen |
| `extra-eisen.yaml` | Eisen die wij toevoegen naast de SVB-bibliotheek (nu één: de verwerkersovereenkomst uit de AVG) |
| `niveau.yaml` | Stap 2: van profiel naar een indicatief SEAL-niveau |
| `eisen-in-gewone-taal.yaml` | Per beoordeelde eis één zin: wat de eis in de praktijk voor u betekent. Beslist niets |

De eisen zelf (tekst, niveau, bron) staan in `data/svb-maatregelen.yaml` van de starter. Die
passen wij niet aan.

## Hoe de tool per eis beslist

1. **Hoort de eis bij het niveau?** Nee: hij valt weg, met de reden "geldt pas vanaf SEAL-x".
2. **Is het een wettelijke eis?** Ja: hij kan niet wegvallen door de scope. Wet gaat voor proportionaliteit.
3. **Klopt de voorwaarde?**
   - Nee: hij valt weg, met de reden uit `voorwaarden.yaml`. Behalve bij een twijfelgeval: dan controleren (zie hieronder).
   - Weet ik niet: hij blijft staan, gemarkeerd **controleren**. De tool laat niets stil wegvallen.
   - Ja, of de eis heeft geen voorwaarde: hij blijft.
4. **Wie regelt het?** De leverancier, dan komt hij in het bestek. De opdrachtgever, dan komt hij op de actielijst.

Elke stap komt in het **spoor** van de eis. Zo is van elke eis te zien waarom hij er staat of niet.

## Een voorwaarde lezen

```yaml
SVB-B-OS-01:
  doelgroep: opdrachtgever
  beoordeeld: ja
  applies_when:
    - een_van: {cloud: ja}
    - een_van: {gevoelige_gegevens: ja, kritiek_proces: ja}
  reden: ...
  citaat: ...
  sterkte: middel
```

Lees `applies_when` zo: **elk streepje moet kloppen, en binnen een streepje is één "ja" genoeg.**
Hier dus: de dienst draait in de cloud, **én** er zijn gevoelige gegevens **of** het proces is kritiek.

- `doelgroep`:
  - `leverancier`: de eis hoort in het bestek;
  - `opdrachtgever`: huiswerk voor de inkoper zelf;
  - `beheerder`: wie de dienst beheert. Dat is de leverancier als die beheert, anders de opdrachtgever.
- `beoordeeld: nee`: nog niet op scope bekeken. De eis blijft staan op grond van het niveau, en de tool zegt dat erbij.
- `reden`: de zin die de inkoper ziet als de eis wegvalt. Een streepje mag een eigen reden hebben. Dan krijgt de inkoper precies de reden die bij het niet-kloppende deel hoort.
- `citaat` en `citaat_uit`: de zin uit de eistekst of uit de bron waarop de voorwaarde rust. **Geen citaat, geen voorwaarde.** De tool weigert een voorwaarde zonder citaat.
- `sterkte`:
  - `sterk`: het citaat noemt het kenmerk letterlijk;
  - `middel`: het citaat wijst erop, maar de vertaling naar de vraag is een keuze van ons.

## Bij twijfel: controleren, niet weglaten

Soms rust een deel van een voorwaarde niet op de eistekst zelf, maar op een bronlijn die zegt dat
de maatregel "niet generiek voor iedere workload" geldt (de ABRO). Is het antwoord op dat deel
"nee", dan weten wij niet zeker dat de eis weg mag. Zo'n deel krijgt daarom:

```yaml
      - een_van: {gevoelige_gegevens: ja}
        reden: ...                 # de gewone reden, voor als dit deel ooit wel hard wordt
        bij_twijfel: controleren
        twijfel_reden: >-
          ... Ga na of uw aankoop zo'n geval is.
```

- Klopt dat deel niet, dan valt de eis **niet** weg. Hij komt bij **Controleren**, met de `twijfel_reden`.
- Klopt een ander deel zonder `bij_twijfel` niet, dan valt de eis gewoon weg. Voorbeeld:
  SVB-B-DS-02 valt weg als de dienst geen clouddienst is, want "niet van de CSP zelf" staat
  letterlijk in de eistekst.
- `bij_twijfel` mag alleen bij `sterkte: middel`. Bij `sterk` noemt het citaat het kenmerk
  letterlijk, en dan is er geen twijfel. De tool weigert het anders.
- Nu gebruikt bij SVB-B-DS-02 en SVB-B-OS-01 (keuze van het team, 9 december). Gevolg: bij de
  BAG-aankoop op SEAL-3 staan die twee nu bij Controleren in plaats van bij Weggelaten.

## Eisen in gewone taal

`eisen-in-gewone-taal.yaml` geeft per beoordeelde eis één zin: wat de eis in de praktijk voor u
betekent. De tool zet die zin bij de eis in de uitkomst (veld `betekent_voor_u`). Een eis zonder
zin krijgt het veld niet. De zin beslist niets en steunt alleen op de eistekst. Houd hem bij
ongeveer 25 woorden; de tool weigert een zin van meer dan 30 woorden.

## Geen technische namen in een zin

Een zin voor de inkoper bevat nooit een interne naam zoals `B_score` of `gevoelige_gegevens`. De
motor zet een naam om met één functie (`in_woorden` in `motor/regels.py`): een vlag krijgt haar
`kort` uit `vlaggen.yaml`, een andere naam de woorden uit `namen_in_zinnen` in `begrippen.yaml`.
Gebruikt u in `niveau.yaml` een nieuwe naam, zet hem dan ook in die tabel; anders weigert de motor
te laden. Een test (`tests/test_gewone_woorden.py`) controleert alle zinnen van de acht testaankopen,
van een lege aankoop en van een aankoop zoals het scherm hem stuurt.

## Een vraag lezen

```yaml
cloud:
  soort: vervolg
  toon_als:
    - een_van: {leverancier_beheert_dienst: [ja, onbekend]}
  als_verborgen:
    waarde: nee
    reden: U beheert de software zelf, dus er is geen clouddienst van een leverancier.
```

- `basis`: iedereen krijgt de vraag.
- `vervolg`: de vraag verschijnt alleen als `toon_als` klopt. Hier: als de leverancier beheert, of als dat nog onbekend is. Verschijnt de vraag niet, dan gebruikt de tool `als_verborgen`, met die reden in de uitkomst.
- `afgeleid`: geen vraag. Het antwoord komt uit de classificatietoets. Voorbeeld: `kritiek_proces`.

## Iets aanpassen, in drie stappen

1. **Pas de regel aan.** Bijvoorbeeld: geef SVB-B-TS-03 geen voorwaarde meer. Haal dan bij die eis `applies_when`, `reden`, `citaat`, `citaat_uit` en `sterkte` weg, en zet er een `toelichting` voor in de plaats.
2. **Draai de tests:** `python -m pytest` vanuit `submissions/JSHICT`.
   - De tests controleren onder meer:
     - elke eis heeft een bron;
     - elke weglating heeft een reden;
     - wettelijke eisen vallen nooit weg;
     - een citaat uit de eistekst staat echt in de eistekst;
     - BAG en GGD verschillen op precies de zeven verwachte eisen: vijf vallen bij de BAG weg, twee zijn er twijfelgevallen en staan bij controleren.
   - Verandert die laatste lijst, dan zegt de test welke eis erbij komt of eraf gaat. Pas dan de lijst `ZEVEN_VERSCHILLEN` in de test aan. Zo is elke inhoudelijke wijziging zichtbaar.
3. **Kijk naar de uitkomst:** `python -m motor --alle` rekent alle testaankopen in `../cases/` opnieuw door.

## Waar de regels op rusten

- **De vlaggen en voorwaarden:** keuze van het team, uitgewerkt naar de scopevoorbeelden van de starter (`tooling/examples/scope-example.yaml`); per voorwaarde staat het citaat in `voorwaarden.yaml`.
- **De meeste B-voorwaarden:** de SVB-*Handreiking Maatregelen en bewijsvoering*, par. 2.1. Die zegt per bron wanneer de SVB haar gebruikt:
  - ABRO alleen bij bijzondere opdrachten;
  - EuroStack alleen als het bestuur extra autonomie vraagt;
  - de Wwke alleen bij kritikaliteit of ketenafhankelijkheid.

**Let op:** de SVB-maatregelen en -handreikingen zijn concept, geen vastgesteld beleid. De uitkomst van de tool is een advies, geen juridische conclusie.
