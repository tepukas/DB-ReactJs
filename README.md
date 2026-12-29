# DriftLT

Lietuvos drifto varžybų rezultatų sistema

## Technologijos

- Microsoft SQL Server
- Python
- Flask
- pyodbc

## Duomenų bazės sukūrimas

1. SQL Server įvykdyti database/schema.sql
2. SQL Server įvykdyti database/data.sql
3. SQL Server įvykdyti database/queries.sql

## Duomenų importavimas

1. LASF dokumentus įkelti į importer/input katalogą
2. Dokumentų informaciją nurodyti sources.csv faile
3. Įdiegti bibliotekas pagal requirements.txt
4. Paleisti importer/import_data.py
5. Sugeneruotą data.sql įvykdyti tuščioje duomenų bazėje

## SQL užklausos

SQL funkcijos ir procedūros pateiktos database/queries.sql faile

Užklausų vykdymo pavyzdžiai pateikti database/test_queries.sql faile

## Backend paleidimas

py -m pip install -r backend/requirements.txt

py backend/app.py

API adresas: http://127.0.0.1:5000/api/health

Naudojamas vietinis SQL Server su Windows autentifikacija
ir Shared Memory prisijungimu

## Duomenų šaltinis

https://www.lasf.lt/lt/sportas/driftas

Trūkstami duomenys saugomi kaip NULL

Dalyvių statistika skaičiuojama pagal turimus duomenis

Apskaičiuoti rezultatai gali skirtis nuo oficialių rezultatų
dėl nepilnų pirminių duomenų