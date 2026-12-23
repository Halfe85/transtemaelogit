# Transtema EL og IT – portalinngang

Statisk iframe som laster https://utgardnet.ddns.net/ med en synlig lenke for direkte tilgang hvis innramming eller innlogging blokkeres. Ingen innlogging, medlemsdata eller API-nøkler skal ligge på GitHub Pages; HumHub håndterer alt på Raspberry Pi.

- main: stabil portalside; Pages publiserer fra /.
- dev/frontend: utvikling av portalsiden.
- backend: HumHub-server på Raspberry Pi.
- dev/backend: test og endringer av serveroppsettet.

Aktiver Pages i Settings → Pages → Deploy from a branch → main → / (root). Privat repository krever et GitHub-abonnement som støtter Pages fra private repoer.

## Innramming

HumHub må bruke gyldig HTTPS. Kontroller serverens X-Frame-Options og Content-Security-Policy (frame-ancestors). Ikke fjern beskyttelsen globalt: begrens eventuell godkjenning til en dedikert, kontrollert portal-origin. Alle prosjektsider under halfe85.github.io deler origin, så vurder eget domene før dette åpnes for medlemsdata. Innlogging i iframe kan blokkeres av SameSite- og tredjepartscookie-regler selv ved tillatt innramming. Behold direkte lenke; ikke svekk cookie-beskyttelsen for å omgå nettleserens personvernregler. Test innlogging, utlogging og tilgangsrettigheter før medlemsdata brukes.
