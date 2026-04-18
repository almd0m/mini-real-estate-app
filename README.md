# Nekretnine Crna Gora

## Kratak opis projekta
Ovo je desktop aplikacija za upravljanje oglasima nekretnina.  
Aplikacija je napravljena u Pythonu, koristi `CustomTkinter` za grafički interfejs i `CSV` fajl za čuvanje podataka.

Cilj projekta je da omogući jednostavan unos, pregled, pretragu, izmjenu i brisanje oglasa kroz jasan desktop interfejs.

## Tehnologije korišćene u projektu
- Python
- CustomTkinter
- CSV fajl kao baza podataka
- Standardna Python biblioteka (`csv`, `pathlib`, `tkinter`, `tempfile`, `os`)

## Funkcionalnosti aplikacije
- dodavanje novih oglasa
- prikaz svih oglasa
- izmjena postojećih oglasa
- brisanje oglasa
- filter po gradu
- filter po tipu oglasa
- kombinovani filter
- sortiranje po cijeni
- sortiranje po kvadraturi
- popup prozor sa detaljima nekretnine
- automatsko učitavanje podataka iz CSV fajla
- automatsko kreiranje CSV fajla ako ne postoji

## Struktura projekta
- `main.py`  
  Ulazna tačka aplikacije. Pokreće GUI i obrađuje eventualne greške pri startu.

- `gui.py`  
  Sadrži kompletan CustomTkinter interfejs, raspored elemenata, formu za unos i izmjenu, filtere, sortiranje, prikaz oglasa i popup prozor za detalje.

- `data_manager.py`  
  Zadužen za rad sa CSV fajlom: kreiranje fajla, učitavanje podataka, dodavanje, brisanje, izmjenu, filtriranje i sortiranje oglasa.

- `validators.py`  
  Sadrži funkcije za validaciju unosa korisnika.

- `utils.py`  
  Sadrži pomoćne funkcije i konstante, kao što su nazivi kolona, normalizacija podataka i generisanje novog ID-a.

- `oglasi.csv`  
  CSV fajl u kojem se čuvaju podaci o oglasima.

- `AGENTS.md`  
  Interni fajl sa pravilima rada i organizacije projekta.

## CSV baza i kolone
Podaci se čuvaju u fajlu `oglasi.csv`.

Kolone u CSV fajlu su:
- `id` – jedinstveni identifikator oglasa
- `tip_oglasa` – tip oglasa, npr. `Prodaja` ili `Izdavanje`
- `tip_nekretnine` – vrsta nekretnine, npr. `Stan`, `Kuća`, `Plac`
- `grad` – grad u kojem se nekretnina nalazi
- `kvadratura` – površina nekretnine
- `cijena` – cijena nekretnine
- `kontakt_vlasnika` – kontakt telefon vlasnika

## Pokretanje aplikacije
### 1. Provjeriti da je Python instaliran
U terminalu pokrenuti:

```bash
python --version
```

### 2. Instalirati zavisnost
Pošto u projektu nema `requirements.txt`, potrebno je instalirati samo `customtkinter`:

```bash
pip install customtkinter
```

### 3. Pokrenuti aplikaciju
Iz korijena projekta pokrenuti:

```bash
python main.py
```

## Kako korisnik koristi aplikaciju
1. Pri pokretanju aplikacija učitava postojeće oglase iz CSV fajla.
2. U lijevom panelu korisnik unosi podatke za novi oglas:
   - tip oglasa
   - tip nekretnine
   - grad
   - kvadratura
   - cijena
   - kontakt vlasnika
3. Klikom na `Dodaj` oglas se čuva i prikazuje u listi.
4. U desnom dijelu aplikacije korisnik može:
   - pregledati sve oglase
   - filtrirati oglase po tipu oglasa i gradu
   - sortirati oglase po cijeni i kvadraturi
5. Svaki oglas ima dugmad:
   - `Detalji` za otvaranje popup prozora
   - `Izmijeni` za popunjavanje forme i uređivanje podataka
   - `Obriši` za brisanje oglasa
6. Nakon svake promjene lista oglasa se automatski osvježava.

## Moguća buduća unapređenja
- dodavanje pretrage po cijeni ili rasponu kvadrature
- dodatni filter po tipu nekretnine
- potvrda i detaljnije poruke nakon svake akcije
- izvoz podataka u drugi format
- vizuelna dorada interfejsa
- dodavanje korisničkog prijavljivanja za više korisnika

## Primjer `.gitignore` fajla
```gitignore
__pycache__/
*.pyc
.venv/
venv/
.vscode/
*.log
.DS_Store
Thumbs.db
```
