# DriftLT

Lietuvos drifto čempionato rezultatų informacinė sistema, skirta 2020–2026 metų PRO, SEMI-PRO ir STREET lygų rezultatų peržiūrai, analizei ir skaičiavimui.

## Funkcionalumas

- Sezonų ir etapų rezultatų peržiūra
- Rezultatų filtravimas pagal sezoną, lygą ir etapą
- Trijų geriausių kiekvienos lygos vairuotojų peržiūra
- Kvalifikacijos ir porinių važiavimų rezultatų peržiūra
- Porinių važiavimų medžio atvaizdavimas
- Vairuotojų dalyvavimo istorija
- Dalyvių ir pergalių statistika
- Etapų ir sezonų taškų skaičiavimas
- Naudotojų registracija ir prisijungimas
- Vairuotojų pridėjimas, redagavimas ir šalinimas

## Sistemos reikalavimai

- Microsoft SQL Server 2022 arba naujesnė versija. Duomenų bazėje naudojama funkcija `GREATEST`.
- SQL Server Management Studio (SSMS)
- Microsoft ODBC Driver 17 arba 18 for SQL Server
- Python 3.13 su `pip` (Flask 3, pyodbc 5, openpyxl ir PyMuPDF diegiami pagal `requirements.txt`)
- Node.js 22.12 arba naujesnė suderinama versija
- React 19 ir Vite 7 (diegiami su `npm ci`)
- Git

## Projekto atsisiuntimas

```bash
git clone https://github.com/tepukas/DB-ReactJs.git
cd DB-ReactJs
```

## Duomenų bazės sukūrimas

SQL Server Management Studio prisijungti prie vietinio SQL Server naudojant Windows autentifikaciją.

Nurodyta eilės tvarka atidaryti ir įvykdyti SQL failus:

1. `database/schema.sql`
2. `database/data.sql`
3. `database/queries.sql`
4. `database/users.sql`

Duomenų bazė sukuriama pavadinimu `DriftLT`.

Faile `database/data.sql` pateikti jau paruošti varžybų duomenys, todėl pirmą kartą paleidžiant sistemą papildomo importavimo atlikti nereikia.

## Backend paleidimas

Projekto pagrindiniame kataloge įdiegti reikalingas Python bibliotekas:

```bash
py -m pip install -r backend/requirements.txt
```

Paleisti backend:

```bash
py backend/app.py
```

Backend adresas:

http://127.0.0.1:5000

API veikimą galima patikrinti adresu:

http://127.0.0.1:5000/api/health

Pagal numatytuosius nustatymus naudojamas vietinis SQL Server su Windows autentifikacija ir Shared Memory prisijungimu.

Kitą SQL Server egzempliorių galima nurodyti aplinkos kintamajame `DRIFT_DB_SERVER`. Atskiros testavimo duomenų bazės pavadinimą galima nurodyti kintamajame `DRIFT_DB_NAME`.

## Frontend paleidimas

Atskirame terminale įvykdyti:

```bash
cd frontend
npm ci
npm run dev
```

Sistema pasiekiama interneto naršyklėje:

http://127.0.0.1:5173

Naudojantis sistema backend ir frontend turi būti paleisti vienu metu.

## Duomenų importavimas

Varžybų rezultatų dokumentai saugomi `importer/input` kataloge.

Importavimui naudojami šie failai:

- `sources.csv` – rezultatų dokumentų sąrašas ir šaltiniai
- `coverage.csv` – sezonų ir etapų sąrašas
- `stage_metadata.csv` – papildoma etapų informacija ir jos šaltiniai
- `converted_report.csv` – originalių dokumentų ir rankiniu būdu paruoštų CSV sąsajos

Norint iš naujo importuoti duomenis, projekto pagrindiniame kataloge reikia įvykdyti:

```bash
py -m pip install -r importer/requirements.txt
py importer/import_data.py
```

Importavimo metu sugeneruojamas `database/data.sql` failas ir importavimo ataskaita `importer/import_report.csv`.

Sugeneruotą SQL failą reikia įvykdyti SSMS. Esamai ankstesnės versijos `DriftLT` bazei pirmiausia paleiskite `database/update_schema.sql`, tada `database/data.sql` ir `database/queries.sql`. Prieš importavimą į naudojamą bazę padarykite atsarginę kopiją. Pakartotinis importas transakcijoje pakeičia varžybų duomenis ir rankiniu būdu pridėtus ar redaguotus vairuotojus.

## Naudojimasis sistema

Varžybų rezultatus ir statistiką galima peržiūrėti neprisijungus.

Norint pridėti, redaguoti arba šalinti vairuotojus, reikia užsiregistruoti ir prisijungti.

Vairuotojų, turinčių susietų varžybų rezultatų, pašalinti negalima.

Slaptažodžiai duomenų bazėje saugomi kaip maišos reikšmės. Naudotojų autentifikacijai naudojamos Flask sesijos.

## Testavimas

SQL funkcijų ir procedūrų vykdymo pavyzdžiai bei kontroliniai testai pateikti `database/test_queries.sql` faile. Paleiskite jį atkūrę duomenis atskiroje testavimo bazėje. Naudodami jos pavadinimą vietoje `DriftLT`, pakeiskite SQL scenarijų kopijose esančias `CREATE DATABASE` ir `USE` eilutes. Kontroliniai įrašai atšaukiami transakcija.

Backend paleidę atidarykite `/api/health`. Patikrinkite registraciją, prisijungimą, naujo testinio vairuotojo pridėjimą, redagavimą ir pašalinimą. Po atsijungimo patikrinkite, ar rezultatų puslapiai tebėra pasiekiami.

Frontend sukompiliavimą galima patikrinti įvykdžius:

```bash
cd frontend
npm run build
```

## Projekto struktūra

- `backend` – API, autentifikacija ir duomenų valdymas
- `database` – duomenų bazės struktūra, duomenys, SQL funkcijos ir procedūros
- `frontend` – React naudotojo sąsaja
- `importer` – varžybų duomenų importavimas ir pirminiai duomenų šaltiniai

## Duomenų šaltiniai

Varžybų rezultatai surinkti iš Lietuvos automobilių sporto federacijos skelbiamų dokumentų:

- https://www.lasf.lt/lt/driftas
- https://www.senas.lasf.lt/lt/driftas/rezultatai/
- https://www.senas.lasf.lt/lt/driftas/reglamentai/

| Metai | Etapo taškų sistema | Sezono įskaita |
| --- | --- | --- |
| [2020](https://cms.lasf.lt/assets/466a97c1-251b-4783-b456-5d1e0b412a2e.pdf), [2021](https://cms.lasf.lt/assets/441fe1e1-4453-4f8e-bd38-47d3d0cfb25f.pdf) | A, 10 % geriausio kvalifikacijos balo ir dvikovų taškai | Silpniausias etapas atmetamas, kai etapų daugiau kaip penki ir vairuotojas pelnė taškų visuose |
| [2022](https://cms.lasf.lt/assets/dcd0c9cd-3e4c-4cc0-816c-d9a6b50bea7e.pdf), [2023](https://cms.lasf.lt/assets/0ef54cce-25f0-4b95-901b-22133eb2f8da.pdf) | B, vietų taškų lentelės | Ta pati silpniausio etapo taisyklė |
| [2024](https://cms.lasf.lt/assets/d9ae1476-f55e-4901-9d3e-6fa1b414d1a0.pdf) | B | Iki penkių geriausių etapų |
| [2025](https://cms.lasf.lt/assets/7a29c1ca-839a-4aa0-bfd6-d4e1963d5b3b.pdf), [2026](https://cms.lasf.lt/assets/49cab0f2-6bbc-4b73-94a3-53727cb27ab6.pdf) | C, atnaujinta dvikovų taškų lentelė | Iki penkių geriausių etapų |

### Duomenų aprėptis

- Etapų protokolai ir metinės suvestinės saugomi atskirais rezultato laukais. Sezono suma perskaičiuojama iš metinėje suvestinėje skelbiamų etapų taškų. Apskaičiuota vieta pateikiama oficialiai klasifikuotiems vairuotojams, kai turimų vietų užtenka taškų lygybei išspręsti.
- `database/test_queries.sql` išveda metinės įskaitos neatitikimus. Dabartiniuose duomenyse iš 1 403 paskelbtų sezono sumų 1 398 sutampa su perskaičiuotomis. Oficialūs taškai ir apskaičiuotas skirtumas pateikiami atskirai.
- Brūkšnys lentelėje žymi trūkstamą arba netaikomą reikšmę. Dalyvių statistika remiasi prieinamais protokolais. Dvikovų medis gali būti dalinis, jei paskelbti tik kai kurie raundai arba nežinomi laimėtojai.
- 2024 m. STREET II etapas Molėtuose atšauktas. LASF metinės suvestinės R2 stulpelis tuščias. [LASF metinė suvestinė](https://cms.lasf.lt/assets/006c0947-95fd-4474-b76f-90bb0188f87f.pdf) · [„Vilnis“ pranešimas](https://archyvas.vilnis.lt/2024/2024-05-10_34.pdf#page=3)
- 2024 m. PRO III ir STREET V etapų nuorodose paskelbti kitų etapų protokolai. Šių dviejų etapų rodomi duomenys paimti iš metinių suvestinių. [LASF rezultatų archyvas](https://www.senas.lasf.lt/lt/driftas/rezultatai/)
- Vairuotojai bazėje turi atskirus ID. Importas sieja vardų rašybos variantus ir stabdomas radus nesuderinamus to paties etapo starto numerius tuo pačiu vardu. Patikrinti rašybos variantai nurodyti importavimo kode. Pavyzdžiui, Dovydo Zdarovinio Žvinakevičiaus trumpesnė pavardės forma sutikrinta pagal komandą. Be licencijos numerio vienodų vardų skirtinguose etapuose ne visada galima patikimai atskirti. [2025 m. PRO suvestinė](https://cms.lasf.lt/assets/0201e6d6-d191-4e0c-9029-2deaea485d9b.pdf#page=2) · [Etapo protokolas](https://worldofdrift.eu/competitions/238)

## Autorius

Tomas Čepukas, Vilniaus kolegija, Programų sistemos, PI24SN.
