# AGENTS.md

## Project Overview
Ovo je desktop aplikacija u Pythonu za upravljanje oglasima nekretnina.
Aplikacija omogućava dodavanje, pregled, pretragu, ažuriranje i brisanje oglasa, uz čuvanje podataka u CSV fajlu.
Projekat treba da ostane jednostavan, pouzdan, modularan i lako objašnjiv kao studentski projekat.

## Allowed Technologies
Dozvoljeno je koristiti samo:
- Python
- CustomTkinter
- CSV fajl kao skladište podataka

## Not Allowed
Nije dozvoljeno uvoditi:
- SQLite
- pandas
- druge baze podataka
- nepotrebne spoljne biblioteke
- nepotrebno komplikovanu arhitekturu

## Expected Project Structure
Preporučena struktura projekta:

- `app.py`
  Ulazna tačka aplikacije. Pokreće glavni prozor i aplikacioni tok.
- `gui.py`
  Sadrži CustomTkinter GUI, raspored elemenata, obradu korisničkih akcija, prikaz oglasa i popup prozor za detalje.
- `data_manager.py`
  Zadužen za rad sa CSV fajlom: kreiranje fajla, čitanje, upis, ažuriranje, brisanje i filtriranje oglasa.
- `validators.py`
  Sadrži validaciju svih korisničkih unosa.
- `models.py`
  Opcioni jednostavan model oglasa ako pomaže čitljivosti. Ne uvoditi složen OOP.
- `config.py`
  Konstante aplikacije: naziv CSV fajla, kolone, osnovne opcije i GUI konstante.
- `utils.py`
  Male pomoćne funkcije koje koriste više modula.
- `oglasi.csv`
  Podaci aplikacije. Kolone su:
  `id, tip_oglasa, grad, kvadratura, cijena, kontakt_vlasnika`

## GUI Rules
Prilikom rada na GUI dijelu obavezno poštovati sljedeće:

- Glavni raspored mora koristiti `grid`
- Ne koristiti `pack` ili `place` za glavni raspored
- Gornji dio prozora je rezervisan za naslov
- Lijevi panel služi za formu za unos i izmjenu oglasa
- Desni ili centralni dio služi za prikaz liste oglasa
- Iznad liste mora postojati red sa filterima
- Lista oglasa treba da bude u `CTkScrollableFrame`
- Dugme `Detalji` otvara poseban `CTkToplevel` prozor
- Raspored treba da bude jasan i stabilan pri promjeni veličine prozora

## Code Style Rules
Kod treba da ostane jednostavan i studentski čitljiv:

- koristiti male i jasne funkcije
- koristiti razumljiva imena funkcija i varijabli
- izbjegavati nepotrebno komplikovan OOP dizajn
- ne praviti jedan ogroman fajl
- logiku raspodijeliti po modulima prema odgovornostima
- komentare pisati samo gdje zaista pomažu razumijevanju
- preferirati jednostavna i direktna rješenja nad “pametnim” ali nečitljivim pristupima

## Validation Rules
Validacija mora biti centralizovana i dosljedna.

Obavezna pravila:
- nijedno polje ne smije biti prazno
- `id` mora biti jedinstven
- `kvadratura` mora biti pozitivan broj
- `cijena` mora biti pozitivan broj
- `grad`, `tip_oglasa` i `kontakt_vlasnika` moraju biti tekstualna polja
- aplikacija ne smije pucati ako je CSV prazan ili ne postoji

Prilikom izmjene oglasa treba voditi računa da postojeći `id` ne bude pogrešno označen kao duplikat ako se mijenja isti zapis.

## CSV Rules
Rad sa CSV fajlom mora biti siguran i predvidiv:

- ako CSV fajl ne postoji, automatski ga kreirati sa ispravnim zaglavljem
- ako je CSV prazan, aplikacija mora nastaviti da radi bez greške
- koristiti standardni Python `csv` modul
- sve operacije brisanja i ažuriranja treba da se oslanjaju na `id`
- pri čitanju i pisanju koristiti stabilan pristup sa zaglavljem kolona
- paziti da se postojeći podaci ne oštete pri izmjenama
- nakon svake promjene osvježiti prikaz oglasa i filtera

## Change Rules
Kod budućih izmjena treba poštovati ova pravila:

- čuvati postojeću funkcionalnost
- uvoditi minimalne i sigurne promjene
- ne mijenjati arhitekturu bez dobrog razloga
- ne uvoditi nove biblioteke ako nisu zaista potrebne
- nove funkcije uklapati u postojeću modularnu strukturu
- svaki dodatak treba da bude lako objašnjiv i usklađen sa stilom projekta

## Run Instructions
Projekat se pokreće iz korijena repozitorijuma:

```bash
python app.py
```

Ako je potrebno, prije pokretanja treba instalirati `customtkinter`.

## Pre-Finish Checklist
Prije završetka bilo kog zadatka u ovom repozitorijumu, provjeriti:

- da li je zadržana postojeća funkcionalnost
- da li glavni GUI raspored koristi `grid`
- da li je CSV rad i dalje siguran kada fajl ne postoji ili je prazan
- da li validacija pokriva obavezna pravila
- da li su izmjene male, jasne i modularne
- da li kod ostaje čitljiv za studentski projekat
- da li su lista oglasa, filteri i detalji i dalje ispravni
