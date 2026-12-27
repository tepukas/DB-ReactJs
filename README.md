# DriftLT

Lietuvos drifto varžybų rezultatų sistema

## Technologijos

- Microsoft SQL Server
- Python

## Duomenų bazės sukūrimas

1. SQL Server įvykdyti database/schema.sql
2. SQL Server įvykdyti database/data.sql

## Duomenų importavimas

1. LASF dokumentus įkelti į importer/input katalogą
2. Dokumentų informaciją nurodyti sources.csv faile
3. Įdiegti bibliotekas pagal requirements.txt
4. Paleisti import_data.py
5. Sugeneruotą data.sql įvykdyti tuščioje duomenų bazėje

## Duomenų šaltinis

https://www.lasf.lt/lt/sportas/driftas