# 3D-Druck Arcade-Joystick (#10364)

## Gehäuse Variante C «Kompakt-Pult» (Entwurf, ungedruckt)
- `gehaeuse-kompakt.scad` → `gehaeuse-kompakt-oberteil.stl/.3mf` + `gehaeuse-kompakt-boden.stl/.3mf`. Bild: `gehaeuse-kompakt.png`.
- 215 × 130 mm, hinten 82 mm, vorn 60 mm hoch; Bedienfeld ca. 10° geneigt, Vorderkante R25 als Handballenauflage.
- Rechtshänder-Anordnung: Joystick rechts, 6 Taster links im Fingerbogen (mittlere Spalte am weitesten hinten).
- Elektronik hinten links: Akkurahmen (unten) **nicht gespiegelt**, Hauptplatine links, Zusatzplatine rechts zum Joystick hin.
- Rückwand nach Platine v0.4: USB-C J12 (38 mm vom linken Platinenrand), Ein/Aus SW1 (12,7 mm), Langloch für das Retro-Kabel hinter der Zusatzplatine.
- **Geschätzt – vor dem Druck prüfen** (Parameter oben im Skript): `button_hole_d` = 28 mm (30-mm-Taster), Schraubbild der Joystick-Platte `stick_screw_dx` × `stick_screw_dy` = 82 × 40 mm, Schrauben `stick_screw_d` = 5,5 mm mit Senkung von oben.
- Verschraubung: 4× M3-Blechschraube (bzw. Spanplattenschraube 3 × 12) von unten durch die Bodenplatte in dreieckige Eckpfosten. Akkurahmen mit 2× M3-Senkkopf von unten durch die Bodenplatte, Mutter oben. Vier Mulden Ø 12,5 mm für Gummifüße.
- Druck (PETG oder PLA, 0,2 mm, 3 Wände, 20 % Infill):
  - Oberteil **auf der Rückwand stehend** (215 × 82 mm Auflage, 130 mm hoch). Ohne Stützen; die Eckpfosten haben dafür 45°-Flächen. Die Tasterlöcher liegen dann waagrecht, ihr oberer Rand hängt leicht durch → bei Bedarf nachfeilen.
  - Bodenplatte flach.
- Neu erzeugen: `openscad -D 'part="top"' -o gehaeuse-kompakt-oberteil.stl gehaeuse-kompakt.scad` (bzw. `part="bottom"`).

## Akkurahmen
- akkurahmen.scad / akkurahmen-606090.stl: Akkurahmen für flachen LiPo 606090 unter Haupt- (100 × 60) und Zusatzplatine (35 × 60). Entwurf, ungedruckt.
  - Akkufach 92 × 62 × 7 mm, nach unten offen, Kabelschlitz zur Zusatzplatine. Deckplatte 1,6 mm mit Öffnung 12 × 12 mm unter den Akku-Lötpunkten (Akkukabel von unten durch, oben verlötet).
  - 6 Dome 4 mm hoch (Ø 2,6 mm für M3-Blechschraube oder Einschmelzmutter): 4 Ecken Hauptplatine, 2 äußere Ecken Zusatzplatine.
  - Befestigung im Gehäuse: 2× M3-Senkkopf von unten durch den Boden, Mutter oben.
  - Platinenunterseite liegt 12,6 mm über dem Gehäuseboden. Maße oben im Skript änderbar.
