# Transtema EL og IT – version/running

Stabil driftsreferanse fra 23. desember 2026: Admidio 5.0.20 på Ubuntu Server ARM64 (Raspberry Pi/Jellytaku), MariaDB 11.4, Caddy med Let's Encrypt og Gmail SMTP. Brukeren har bekreftet HTTPS og iframe-visning etter konfigurasjonsendringen.

- Medlemsside: https://utgardnet.ddns.net/
- GitHub Pages: https://halfe85.github.io/transtemaelogit/
- Caddy tar imot TCP 80/443 og videresender til 127.0.0.1:8080; databasen er kun tilgjengelig i Docker-nettverket.
- Docker-prosjektet heter admidio-local; begge tjenester har restart-policy unless-stopped.

## Kildekode

Offisiell Admidio-kildekode er låst som git-submodule til v5.0.20, commit `3af473843831dddc99d539b9c8960e5b88b0e4ae`. Upstream-lisens og kreditering beholdes. Dette er en ren kildereferanse, ikke en eksport av den kjørende containeren.

```sh
git clone --branch version/running --recurse-submodules https://github.com/Halfe85/transtemaelogit.git
```

## Driftsoppsett

`compose.yml` og `Caddyfile` er rekonstruert fra det rapporterte fungerende oppsettet. Ingen direkte tilgang til Pi-en ble brukt under denne oppdateringen. Faktiske lokale endringer utover det rapporterte oppsettet er ikke verifisert eller kopiert.

### Eksisterende Pi

Behold ~/admidio-local/.env og alle Docker-volumene uendret. Sammenlign repoets filer med lokale filer før eventuell endring. Ikke kjør en ny installasjon over den eksisterende databasen, og ikke kjør docker compose down -v.

### Ny installasjon

Forutsetter Docker Engine med Compose-plugin og Caddy installert på Ubuntu Server. Opprett lokal .env fra .env.example. Sett to forskjellige tilfeldig genererte passord (openssl rand -hex 32) og chmod 600 .env. Start med sudo docker compose up -d. Fullfør Admidio-oppsettet lokalt eller med begrenset tilgang før tjenesten gjøres offentlig.

Aktiver Caddyfile på en dedikert server etter å ha kontrollert eksisterende Caddy-konfigurasjon:

```sh
sudo install -m 644 Caddyfile /etc/caddy/Caddyfile
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl enable --now docker caddy
sudo systemctl reload caddy
```

DDNS må peke på serverens offentlige IP, og ruteren må videresende TCP 80 og 443 til Pi-en. Port 8080 og 3306 skal ikke eksponeres. SMTP konfigureres i Admidio (smtp.gmail.com, port 587, STARTTLS); SMTP-brukernavn og app-passord skal ikke ligge i Git.

## Iframe og sikkerhet

Caddyfile gjengir den rapporterte iframe-konfigurasjonen: en ekstra CSP frame-ancestors-regel tillater egen origin og halfe85.github.io; bare Admidios sesjonscookie omskrives til SameSite=None. Secure og HttpOnly beholdes. Dette reduserer SameSite-beskyttelsen mot CSRF og nettlesere kan fremdeles blokkere tredjepartscookies. Tillatelsen gjelder hele GitHub Pages-originen, ikke bare prosjektstien. Test innlogging, utlogging og CSRF-beskyttelse før produksjonsbruk med ekte medlemsdata. Direkte navigasjon er det sikrere og mer robuste alternativet.

## Data og sikkerhet

Git inneholder bare kode og driftsoppsett. Database, medlemsopplysninger, Admidio-konfigurasjon med hemmeligheter, SMTP-passord, lokale opplastinger, driftsplugins og TLS-nøkler lagres lokalt. Ikke kopier hele containerens filsystem, Docker-volumer eller /var/lib/caddy til GitHub. Ikke bruk git add . i en driftskatalog. Dette er ikke en sikkerhetskopi av data eller en full kopi av serveren.

## Videre utvikling

Behold version/running som stabil referanse. Opprett en separat utviklingsbranch for Angular og Python med samme funksjonelle mål. main er kun GitHub Pages-innpakningen.
