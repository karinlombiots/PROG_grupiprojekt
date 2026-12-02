# Töögraafiku automaatne ümberkujundamine

LTAT.03.001 aine grupiprojekt

# Programmi eesmärk

Programmi eesmärk on automatiseerida Excelis koostatud töötajapõhise töögraafiku teisendamine kuupäevapõhiseks vaateks, et parendada töögraafiku jälgimist. Programm liigitab töövahetused etteantud tähiste põhjal ning koondab töötajate nimed ja tööajad vastavatesse kategooriatesse.

# Programmi kirjeldus 

Programm impordib töövahetuste andmed algsest Exceli failist ning teisendab need uude Exceli faili, kus töötajad on organiseeritud kuupäevade ja etteantud kategooriate järgi.
Programmi põhifunktsionaalsus:
- Exceli faili avamine. Kasutaja valib Exceli faili, programm loeb failist töötajate nimed, kuupäevad, tööajad, kategooria tähised. 
- Töövahetuste liigitamine. Programm eristab tähiste põhjal päevased ja öised töövahetused, assisteerimise, taga/eri tööülesanded.
- Arvestada töötajate kategooriate ajutiste muutustega.
- Tuvastada ja lisada asendajaid.
- Töögraafiku koostamine. Programm paigutab töötajate nimed ja tööajad kuupäevade ning tööülesannete kategooriate järgi uude tabelisse. 
- Tulemuste salvestamine. Programm salvestab uue töögraafiku Exceli failina.
- Pärast uue Exceli töögraafiku salvestamist küsib programm Thonny Shellis töötaja nime.
- Seejärel küsib programm töötaja nime, Sisesta töötaja nimi nii, nagu see on algses töögraafikus. Suur- ja väiketähtedel pole vahet. Kui nime ees on kategooriatähis `R` või `C`, sisesta ainult nimi.
- Programm kuvab valitud kuu töövahetuste kuupäevad, kellaajad ja kestused ning tööpäevade arvu ja töötundide summa.
- Järgmise töötaja andmete vaatamiseks sisesta tema nimi. Päringu lõpetamiseks sisesta `0`.
  
# Programmi kasutamiseks ettevalmistamine

- Programmi käivitamiseks kasutatakse Thonny tarkvara.
- Andmetöötluseks kasutatakse teeki pandas.
- Exceli failide loomiseks, muutmiseks ja vormindamiseks kasutatakse teeki openpyxl.

Programmi käivitamine koosneb viiest etapist, mis hõlmavad projekti allalaadimist, teekide seadistamist, programmi käivitamist, sisendandmete sisestamist ja väljundfaili avamist. Esmakordsel kasutamisel tuleb alla laadida [Projekti GitHubi repositoorium](https://github.com/karinlombiots/PROG_grupiprojekt), paigaldada Pythonis vajalikud teegid. Järgmistel kasutuskordadel piisab programmi käivitamisest ja vajalike sisendandmete sisestamisest, eeldusel et vajalikud failid ja teegid on olemas. Programmi käivitamise ja kasutamise etapid on esitatud joonisel 1.

```mermaid
flowchart LR
    A[" Laadi projekt alla<br/>GitHub → Download ZIP"]
    B[" Paigalda teegid<br/>pandas ja openpyxl"]
    C[" Käivita programm<br/>main.py → F5"]
    D[" Sisesta andmed<br/>Faili nimi, kuu ja aasta"]
    E[" Ava väljundfail<br/>Uus Exceli töögraafik"]

    A --> B --> C --> D --> E
```

*Joonis 1. Programmi käivitamise ja kasutamise etapid.*

# Programmi käivitamine

1. Vali Thonny menüüst File → Open.
2. Ava projekti alamkaustas konverteerija asuv fail main.py.
3. **Veendu, et algne Exceli fail ja ülejäänud Pythoni failid asuvad samas kaustas**.
4. Käivita programm, vajutades klahvi F5 või rohelist käivitusnuppu.
5. Pärast graafiku salvestamist sisesta Thonny Shellis töötaja nimi. Programm kuvab tema töövahetused ning valitud kuu tööpäevade arvu ja töötundide summa.
6. Järgmise töötaja andmete vaatamiseks sisesta tema nimi. Programmi lõpetamiseks sisesta 0.

# Programmi kasutamine
   
Pärast programmi käivitamist tuleb Thonny Shellis sisestada järgmised andmed:
- Konverteeritavgraafik: Detsember2025.xlsx
- Graafiku kuu:	Detsember
- Graafiku aasta:	2025

Pärast andmete sisestamist koostab programm automaatselt **uue Exceli töögraafiku**.

Seejärel küsib programm tööta

# Programmi väljund
Uus Exceli fail salvestatakse alamkausta konverteerija.

Väljundfaili nimi moodustatakse kasutaja sisestatud aasta ja kuu põhjal.

Näiteks:

*Uus 2025_Detsember.xlsx*

Valminud töögraafiku saab avada Excelis.

# Programmi kasutamise tingimused
- Sisendfail peab olema Exceli formaadis ja vastama näidisfaili struktuurile.
- Sisendfail peab sisaldama kuupäeva veergu KP ja nädalapäeva veergu NP.
- Töövahetused peavad olema esitatud toetatud vormingus, näiteks 8-16, 8.30-17 või 22-8.
- Öövahetusena käsitletakse kell 22.00 algavaid vahetusi.
- Töötajate kategoriseerimine põhineb programmis määratud nimekirjadel ja kategooriatähistel.

# Autorid
- Karin Lombiots
- Liis Meier









