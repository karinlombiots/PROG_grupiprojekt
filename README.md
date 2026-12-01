# PROG_grupiprojekt
LTAT.03.001 aine grupiprojekt
Töögraafiku automaatne ümberkujundamine
1. Projekti eesmärk
Projekti eesmärk on automatiseerida Exceli formaadis töögraafiku ümberkujundamine, et vähendada käsitsi tehtavat tööd ning muuta igapäevase töökorralduse jälgimine mugavamaks.

Programm loeb algsest Exceli failist töötajate töövahetused ja koostab uue töögraafiku, milles töötajad on esitatud kuupäevade ning töökategooriate kaupa.
2. Programmi funktsionaalsus
Programm võimaldab:
- lugeda andmeid Exceli failist;
- eraldada töövahetused kuupäevade kaupa;
- kontrollida töövahetuste vormingut;
- jagada töötajad erialatöötajateks, valmistajateks ja abitöötajateks;
- arvestada kategooriatähistega R ja C ning lisada asendajaid;
- eraldada kell 22.00 algavad öövahetused;
- sorteerida päevased vahetused algusaja ja kestuse järgi, paigutades südaööl lõppevad vahetused kategooria lõppu;
- koostada ja vormindada uus Exceli töögraafik.
3. Programmi tööpõhimõte
```mermaid
flowchart TD
    A[Exceli sisendfail] --> B[main.py: faili lugemine ja kasutaja sisend]
    B --> C[generate_schedule]
    C --> D[get_daily_shifts: päeva vahetuste leidmine]
    D --> E[separate_employees: kategoriseerimine]
    E --> F[Erialatöötajad]
    E --> G[Valmistajad]
    E --> H[Abitöötajad]
    E --> I[Öövahetus]
    F --> J[write_day: andmete kirjutamine]
    G --> J
    H --> J
    I --> J
    J --> K[Exceli tabeli vormindamine]
    K --> L[Uue Exceli faili salvestamine]
```
Programm töötleb sisendfaili päevade kaupa. Töötajate nimed ja vahetused paigutatakse vastavatesse veergudesse. Iga päeva andmed eraldatakse tabelis piirjoontega.
4. Kasutatud tehnoloogiad
Tehnoloogia	Kasutuseesmärk
Python 3	Programmi põhiloogika ja andmete töötlemine
pandas	Exceli failist andmete lugemine ja töötlemine
openpyxl	Uue Exceli töövihiku loomine ja vormindamine
re	Regulaaravaldiste abil vahetuste tuvastamine ja töötlemine
pathlib	Failiteede koostamine


Fail	Kirjeldus
main.py	Programmi käivitusfail. Küsib kasutajalt faili nime, kuud ja aastat ning käivitab graafiku koostamise.
shift_sorting.py	Töövahetuste tuvastamine, töötajate kategoriseerimine ja sorteerimine.
workbook_creation.py	Exceli töövihiku loomine, andmete kirjutamine, vormindamine ja salvestamine.
Detsember2025.xlsx	Näidissisendfail.
README.md	Projekti kirjeldus ja kasutusjuhend.
LICENSE	Projekti litsents.


5. Programmi käivitamine Thonnys
5.1. Projekti allalaadimine
1. Ava projekti GitHubi repositoorium.
2. Vali Code → Download ZIP.
3. Paki ZIP-fail lahti.
4. Ava Thonny
5.2. Vajalike teekide paigaldamine
    1. Vali Thonny menüüst Tools → Manage packages....
    2. Otsi teeki pandas ja vajuta Install.
    3. Otsi teeki openpyxl ja vajuta Install.
Teegid tuleb paigaldada ainult juhul, kui need ei ole Thonny kasutatavas Pythoni keskkonnas juba olemas. re ja pathlib kuuluvad Pythoni standardteeki ning neid ei ole vaja eraldi paigaldada.
5.3. Programmi avamine
1. Vali File → Open.
2. Ava projekti alamkaustas konverteerija asuv fail main.py.
3. Veendu, et ülejäänud Pythoni failid ja konverteeritav Exceli fail asuvad samas kaustas.
4. Vajuta rohelist käivitusnuppu või klahvi F5.
Teisi Pythoni faile ei ole vaja eraldi käivitada.
6.4. Andmete sisestamine
Pärast programmi käivitamist sisesta Thonny Shellis konverteeritava faili nimi koos laiendiga .xlsx, graafiku kuu ja aasta. Iga sisestuse järel vajuta Enter.

Näide:
Konverteeritav graafik: Detsember2025.xlsx
Graafiku kuu: Detsember
Graafiku aasta: 2025
Programmi eduka töö korral kuvatakse teade Graafik salvestatud: koos väljundfaili täieliku asukohaga.
5.5. Tulemuse avamine
Ava kaust konverteerija ja selles loodud fail Uus 2025_Detsember.xlsx Excelis või muus XLSX-faile toetavas rakenduses.

6. Programmi sisend ja väljund
Sisend
Sisendiks on kindla struktuuriga Exceli fail. Veerg KP sisaldab kuupäeva numbrit ja veerg NP nädalapäeva. Töötajate veerud algavad neljandast veerust. Valikuline veerg Asendaja võib sisaldada asendaja nime ja töövahetust.

Illustratiivne sisend:
KP	NP	Muu	Argon	Neon	Osmium	Lithium
1	E		8-16	22-8	9-17	8-14
2	T		9-17	8-16	8-16	V


Väljund
Väljundiks on uus Exceli töövihik nimega Uus {aasta}_{kuu}.xlsx. Töölehe nimi vastab kasutaja sisestatud kuule. Fail salvestatakse programmi kausta.

Erialatöötajad paigutatakse kahele nime ja tööaja veerupaarile. Öövahetused, valmistajad ja abitöötajad paigutatakse eraldi veerupaaridesse. Väljundis kasutatakse valmistajate puhul pealkirja Assisteerimine ja abitöötajate puhul pealkirja Taga/eri.

Illustratiivne väljund:
Nädalapäev	Päev	Erialatöötaja	Kell	Erialatöötaja	Kell	ÖÖ	Kell	Assisteerimine	Kell	Taga/eri	Kell
E	1	Argon	8-16			Neon	22-8	Osmium	9-17	Lithium	8-14
T	2	Neon	8-16	Argon	9-17			Osmium	8-16		


Näidistabelid selgitavad andmete ümberkujundamise loogikat ega ole tegeliku faili kuvatõmmised. Tegelikus väljundis on osa pealkirju ühendatud ja erialatöötajate nimeveerud pealkirjata.
7. Programmi piirangud
- Sisendfail peab vastama programmis eeldatud tabelistruktuurile.
- Töövahetused peavad olema toetatud vormingus, näiteks 8-16, 8.30-17 või 22:00-8:00. Kontrollitakse vormingut, mitte kellaaegade sisulist kehtivust.
- Töötajate kategoriseerimine põhineb programmis määratud nimekirjadel ja kategooriatähistel.
- Kuu ja aasta sisestab kasutaja ning programm ei kontrolli nende vastavust sisendfailile.
- Päeva väljundridade arv sõltub erialatöötajate arvust. Kui mõnes teises kategoorias on rohkem töötajaid kui päevale eraldatud ridu, ei pruugi kõik vahetused väljundisse jõuda.
- Sama kuu ja aastaga uuesti käivitamisel kirjutatakse sama nimega väljundfail üle.
8. Autorid
- Karin Lombiots
- Liis Meier
