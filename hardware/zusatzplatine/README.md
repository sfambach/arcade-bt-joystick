# Retro-Zusatzplatine (Arcade-Joystick #10364)
Steckt an J11 der Hauptplatine (bis 21.12. J8) (kurze Kante), Kabel geht nach hinten raus. Optional.
- 2× 74HC595 (3,3 V) → 3× SN7407 (5 V, open collector) → J2 2×10 Retro-Port, ICs SMD (SOIC, Stefan 16.12.).
- J2: 1–16 Leitungen, 17 GND, 18 Host-5V, 19/20 Rückkanal über Teiler 10k/20k.
- Erzeugt mit ../hauptplatine/generator/build.sh (design_zusatz.py). Später ersetzbar durch CPLD-Version 2.0.
- Layout v0.1 (16.12.): `hauptplatine/generator/route_zusatz.sh` + `fertigung_zusatz.sh`. 35 × 60, M3 in allen 4 Ecken, J1-Buchse an der linken Kante (Mund 0,42 mm über der Kante, stößt an den Körper von J8; Hauptplatine und Zusatzplatine bündig oben, Spalt 1 mm), J2 an der hinteren Kante. DRC: 0 offen, 0 Fehler.
- 18.12. Lagerteile (Stefan OK): U5/U6 74HC595 DIP-16, U7–U9 74LVC07A SOIC-14 an +3V3 (open drain, 5-V-fest), J1 aus 2×40-Buchse abgewinkelt. Legende im Bestückungsdruck in den DIP-Körpern. Neu platziert/geroutet, DRC 0.
- 18.12. 23:15 (Stefan): J1 2×10-Buchse (passend zu J8 2×10, Pins 11–19 Reserve-IOs, unbelegt). U6 stehend unter U5, Kleinteile neu verteilt.
- 01.01.2027 (Stefan): Version 1.0 = erste bestellte Fassung. Gerber-ZIP heißt jetzt nach Platine + Version (z. B. `Arcade-Joystick-…-v1.0.zip`), damit die Logistik eine JLCPCB-Bestellung der Revision zuordnen kann. Sonst keine Änderung.
