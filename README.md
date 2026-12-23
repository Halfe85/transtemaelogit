# Transtema EL og IT – version/running

Referanseversjon av Admidio 5.0.20, som er bekreftet kjørende på Raspberry Pi (Ubuntu Server ARM64) sammen med MariaDB 11.4. Siden er tilgjengelig lokalt på http://192.168.50.65:8080. Containerne var healthy ved siste rapporterte kontroll og har restart-policy unless-stopped.

## Kildekode og lokal drift

Offisiell Admidio-kildekode er låst som git-submodule til v5.0.20, commit `3af473843831dddc99d539b9c8960e5b88b0e4ae`. GPL-2.0-lisensen og upstream-kreditering beholdes. Kildekode er en separat, ren referanse; det er ikke eksportert filer fra den kjørende containerens skrivbare volumer.

```sh
git clone --branch version/running --recurse-submodules https://github.com/Halfe85/transtemaelogit.git
```

Compose-oppsettet gjenskaper de kjørende tjenestene, men erstatter lokale hemmeligheter med variabler. Dette er ikke en full backup av Pi-en. Ikke kjør en ny installasjon over eksisterende database med endrede passord. På den eksisterende Pi-en beholdes ~/admidio-local/.env uendret og Docker-prosjektet admidio-local.

Ved helt ny installasjon: opprett lokal .env fra .env.example, erstatt tomme passord med to unike tilfeldig genererte passord (openssl rand -hex 32), og sett korrekt LAN_IP. Begrens .env til chmod 600. Start med sudo docker compose up -d.

## Data og sikkerhet

Git skal bare inneholde kode og driftsoppsett. Database, hemmeligheter, faktisk Admidio-konfigurasjon, opplastinger, plugins installert i drift og sikkerhetskopier lagres lokalt. Ikke kopier hele den kjørende containeren eller Docker-volumene til repoet. Ikke bruk git add fra en katalog som inneholder driftsdata. Hold port 3306 lukket, og ikke eksponer installasjonsveiviseren eller medlemsdata på internett før sikkerhet og HTTPS er verifisert.

## Neste utviklingssteg

Opprett en separat utviklingsgren basert på version/running. Erstatt PHP-funksjonalitet gradvis med Angular og Python, basert på funksjonell referanse og testede krav. Behold version/running som stabil referanse. GitHub Pages (main) viser bare iframe til Raspberry Pi.
