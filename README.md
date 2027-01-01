# DriftLT

Lietuvos drifto čempionato rezultatų informacinė sistema

Sistemoje pateikiami 2020–2026 metų STREET, SEMI-PRO ir PRO lygų rezultatai

## Technologijos

- Microsoft SQL Server
- Python
- Flask
- pyodbc
- React
- Vite

## Funkcionalumas

- Sezonų ir etapų rezultatų peržiūra
- Rezultatų filtravimas pagal sezoną, lygą ir etapą
- Trijų geriausių sezono vairuotojų peržiūra
- Kvalifikacijos ir porinių važiavimų rezultatai
- Porinių važiavimų medis
- Vairuotojų dalyvavimo istorija
- Dalyvių ir etapų pergalių statistika
- Etapo ir sezono taškų skaičiavimas
- Naudotojų registracija ir prisijungimas
- Vairuotojų pridėjimas, redagavimas ir šalinimas

## Duomenų bazės sukūrimas

SQL Server aplinkoje iš eilės įvykdyti:

1. database/schema.sql
2. database/data.sql
3. database/queries.sql
4. database/users.sql

## Duomenų importavimas

1. Rezultatų dokumentus įkelti į importer/input katalogą
2. Dokumentų informaciją nurodyti sources.csv faile
3. Įdiegti bibliotekas

```bash
py -m pip install -r importer/requirements.txt
```

4. Paleisti importavimo programą

```bash
py importer/import_data.py
```

5. Sugeneruotą data.sql failą įvykdyti duomenų bazėje

Pakartotinis importavimas atkuria importuotus varžybų duomenis

## SQL užklausos

SQL funkcijos ir procedūros pateiktos database/queries.sql faile

Užklausų vykdymo pavyzdžiai pateikti database/test_queries.sql faile

## Backend paleidimas

```bash
py -m pip install -r backend/requirements.txt
py backend/app.py
```

API adresas: http://127.0.0.1:5000/api/health

Naudojamas vietinis SQL Server su Windows autentifikacija
ir Shared Memory prisijungimu

## Frontend paleidimas

```bash
cd frontend
npm install
npm run dev
```

Programos adresas: http://127.0.0.1:5173

Frontend paruošimas:

```bash
npm run build
```

## Naudotojai

Rezultatų peržiūra prieinama neprisijungus

Prisijungę naudotojai gali pridėti, redaguoti ir šalinti vairuotojus

Vairuotojai, turintys varžybų rezultatų, negali būti pašalinti

Slaptažodžiai duomenų bazėje saugomi kaip maišos reikšmės

Autentifikacijai naudojamos Flask sesijos

## Duomenų šaltiniai

https://www.lasf.lt/lt/driftas

https://www.senas.lasf.lt/lt/driftas/rezultatai/

Trūkstami duomenys saugomi kaip NULL

Dalyvių statistika skaičiuojama pagal turimus duomenis

Apskaičiuoti rezultatai gali skirtis nuo oficialių rezultatų
dėl nepilnų pirminių duomenų