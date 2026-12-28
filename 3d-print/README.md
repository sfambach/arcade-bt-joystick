# 3D-Druck Arcade-Joystick (#10364)

## Gehäuse Variante C «Kompakt-Pult» (Entwurf, ungedruckt)
- `gehaeuse-kompakt.scad` → `gehaeuse-kompakt-oberteil.stl/.3mf` + `gehaeuse-kompakt-boden.stl/.3mf`. Bild: `gehaeuse-kompakt.png`.
- 190 × 130 mm, hinten 87 mm, vorn 65 mm hoch; Bedienfeld ca. 10° geneigt, Vorderkante R25 als Handballenauflage. Die Höhe ergibt sich aus dem mittleren Taster (37 mm ab Auflage + RGB-Platine, Stecker, Kabel ≈ 50 mm) über der Elektronik und dem Joystick (43 mm). Für die langen Mikroschalter-Taster (60 mm) `h_rear = 95`, `h_front = 73` setzen.
- Rechtshänder-Anordnung: Joystick rechts, 6 Taster links im Fingerbogen (mittlere Spalte am weitesten hinten).
- Elektronik hinten mittig: Akkurahmen (unten) **nicht gespiegelt**, Hauptplatine links, Zusatzplatine rechts zum Joystick hin.
- Rückwand nach Platine v0.4: USB-C J12 (38 mm vom linken Platinenrand), Ein/Aus SW1 (12,7 mm), Langloch für das Retro-Kabel hinter der Zusatzplatine.
- Maße von Stefan (28.12.2026), Parameter oben im Skript:
  - Joystick-Platte 65 × 97 mm **hochkant** (lange Seite von vorn nach hinten, direkt neben den Tastern), von unten geschraubt: 4× M4-Blechschraube in Sacklöcher Ø 3,3, Raster 39,5 × 84,5 mm wie bei Standard-Arcadegehäusen (die Langlöcher passen). Alternativ `stick_mount = "carriage"`: quadratische Löcher 4,2 mm für M4-Schlossschrauben von oben, Mutter unten. Das Bedienfeld ist unter der Platte auf 5 mm verstärkt, oben bleibt es geschlossen. Unter der Platte sind 43 mm Platz für den Joystick und sein Kabel.
  - Taster `button_type`: `"mittel"` (klarer Schraubtaster mit RGB-Platine, Standard) und `"gross"` (Mikroschalter) Loch 28 mm; `"klein"` (Snap-in) Loch 30 mm, das Bedienfeld wird dann von innen auf 2 mm ausgedünnt.
- Verschraubung: 4× M3-Blechschraube (bzw. Spanplattenschraube 3 × 12) von unten durch die Bodenplatte in dreieckige Eckpfosten, die bis unter das Bedienfeld gefüllt sind; Schrauben versenkt. Akkurahmen mit 2× M3-Senkkopf von unten durch die Bodenplatte, Mutter oben. Vier Mulden Ø 12,5 mm für Gummifüße.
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
