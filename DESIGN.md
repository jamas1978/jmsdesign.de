# JMS Design — Gestaltungsstandard

## Ziel
Eigenständiges Editorial-Portfolio für Creative Direction und Creative Leadership. Die Arbeiten und die nachweisbare persönliche Rolle stehen im Mittelpunkt. Keine generische SaaS-Ästhetik.

## Gestaltung
- Inter Tight lokal ausliefern (variable WOFF2, SIL OFL 1.1); keine externen Google-Fonts-Verweise. Inter Tight; zentrale Rollen in styles.css verwenden. Hero bleibt eigenständige Display-Typografie. H1 Tracking -.055em, H2 -.050em; Zeilenabstände Hero .95, H1 1, H2 .98, H3 1.08, Lead 1.25, Copy 1.5.
- Spacing-Tokens: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 160 CSS-Pixel. Responsive clamp-Werte und optisch begründete Ausnahmen sind zulässig.
- Case-Innenabstand oben: 32px Desktop, 24px Mobile; seitlich 24px Desktop, 16px Mobile. Case-Nummer, Beschreibung und Rolle auf allen Geräten erhalten.
- JMS-Farbrollen: Background #F4F3EF, Paper #FBFAF7, Ink #131217, Muted #6E6A70, Pink #CE2D78. Kundenfarben projektspezifisch erhalten; für lesbaren Text ggf. dunklere Varianten nutzen. WCAG AA: 4.5:1 normaler Text, 3:1 große Schrift.
- Kompetenzbegriffe als Text mit Mittelpunkten, nicht als Pill-Badges oder scheinbare Schaltflächen. Interaktive Elemente durch klare Zustände kennzeichnen.
- Zusätzliche Projekte als redaktionelle Liste mit nativen Details/Summary, Trennlinien und einfachem Plus/Minus. Keine dekorativen Bento-Card-Farben.
- Originalarbeiten und vorhandene WebP-Varianten unverändert erhalten. Keine Neukomprimierung, Größenänderung, Formatkonvertierung, Änderung der Bildquellen oder Bildausschnitte zur Performance-Optimierung ohne ausdrückliche Freigabe des Eigentümers. Bildqualität und bestehende Inszenierung haben Vorrang vor Lighthouse-Punkten.
- Statische Basis: keine Scroll-Reveals, automatischen Animationen oder Lenis. Motion erst nach ausdrücklicher Freigabe und mit reduced-motion-Fallback.
- Keine dekorativen Noise-Overlays oder Glow-Effekte. Bestehende Markenidentität respektieren.

## Qualitätssicherung
DE und EN konsistent halten. Desktop, Tablet, Mobile, Tastaturbedienung, Fokus, Textkontraste, Bildbeschnitt und Überläufe prüfen. Bei Änderungen an Assets Cache-Versionen/Deployment prüfen. Nicht ausgeführte Browsertests ausdrücklich als offen dokumentieren.
