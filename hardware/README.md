# RGB-Ersatzplatine für Arcade-Taster SJ@JX (v0.1, ungetestet)

Ersetzt die LED-Platine im 30-mm-Taster SJ@JX. Beitrag: https://www.fambach.net/?p=10364

## Aufbau
- Runde Platine 22,6 mm, 1,2 mm dick, 2 Befestigungslöcher 2,0 mm im Abstand 19,9 mm (Maße: ../taster-masse.md)
- SW1: MX-kompatibler Tastaturschalter (MX-Footprint mit Löchern für 5-Pin-Schalter)
- D1, D2: SK6812 MINI (3,5 × 3,5 mm), adressierbar, in Kette D1 → D2
- JP1: Lötbrücke, schließen wenn D2 nicht bestückt ist
- C1, C2: 100 nF 0805
- J1 (Unterseite): JST GH 5-pol. 1 = GND, 2 = +5 V, 3 = DIN, 4 = DOUT, 5 = Taster (schaltet gegen GND) (v0.3, Stefan 16.12.: GND außen und bis zum Joystick durchgezogen, DIN/DOUT in der Mitte)

Jeder Taster hat ein eigenes Kabel zur Hauptplatine; die LED-Kette wird dort geschlossen (DOUT eines Tasters → DIN des nächsten).

## Dateien
- `smd/` KiCad-Projekt, Schaltplan-PDF, DRC-Bericht, Bilder
- `smd/fertigung/` Gerber-ZIP, BOM und CPL für JLCPCB (LCSC: C49678 100 nF, C2886570 SK6812mini; JST GH noch offen, Drehung in der JLC-Vorschau prüfen)
- `generator/` Skripte: `sh build.sh smd` (Schaltplan, Platzierung, Freerouting, DRC, Bilder), `python3 outputs.py smd`

## Annahmen / offen
- Schalter-Pins im MX-Standardraster (abgeleitet aus Mittelloch 3,9 mm und Gehäuse 13,6 × 13,0 mm)
- Lage der Schalter-Pins zu den Befestigungslöchern wie auf den Fotos angenommen
- Helligkeit der flachen SMD-LEDs durch 16 mm bis zur Kappe ungetestet
- Hauptplatine braucht Pull-up am Tastereingang (bisher 4,7 kΩ + 100 nF)

## Ausblick Version 2.0 (Stefan 16.12.2026)
Retro-Port mit CPLD (XC9572XL, 3,3 V, 5-V-tolerant, Open-Drain) statt 2× 74HC595 + 3× SN7407N. Der ESP32-S3 programmiert ihn per JTAG (SVF/XSVF-Player) je nach Systemprofil; Adapter für SNES/Mega Drive brauchen dann keine eigenen Chips. Version 1 bleibt bei 595 + 7407 (günstiger, DIP-Sockel).

## Designregeln Hauptplatine: USB-C und IP5306 (16.12.2026)
- D+/D− als Differenzpaar, 90 Ω, parallel und kurz, Längenunterschied < 1 mm (USB Full Speed, 12 Mbit/s), keine Stichleitungen.
- A6/B6 (D+) und A7/B7 (D−) direkt an der Buchse verbinden; möglichst ohne Vias, sonst je Leitung gleich viele.
- Durchgehende GND-Fläche unter dem Paar, keine Schlitze; keine anderen Signale daneben.
- ESD-Schutz (z. B. USBLC6-2SC6) direkt an der Buchse.
- CC1 und CC2 je eigener 5,1-kΩ-Widerstand nach GND (nie gemeinsam).
- VBUS breit (≥ 1 mm, 2 A), Eingangskondensator am IP5306.
- IP5306: Massepad mit großem Loch (Ø ~1,5–2 mm) zum Löten von unten, plus Thermovias; Spule und Kondensatoren nah am Chip, kurze Schleife SW–Spule.
- USB-C-Buchse mit THT-Haltelaschen.

## Hauptplatine Schaltplan v0.1 (16.12.2026)
- hauptplatine/kicad/: Schaltplan (A3), PDF, Stückliste; Erzeugung `sh hauptplatine/generator/build.sh` (prüft Netzliste gegen design.py).
- Seit 16.12. ESP32-S3-WROOM-1-N8 direkt (statt DevKitC-1) + AP2112K-3.3, EN 10k/1µ + RESET, BOOT an IO0.
- Annahmen: IP5306-LED-Pins frei (Akkustand misst der ESP an IO1); SW1 schaltet ein, ESP kann über Q1/IO2 «lang drücken» und sich ausschalten bzw. wachhalten; 3,3 V für Modul, Pull-ups und 595 aus dem AP2112K; RX-Teiler 10k/20k; unbenutzte Gatter-Eingänge auf GND.
- Offen: LCSC-Nummern; Platine (Antenne am Rand, Kupfer-Sperrfläche; Massepad mit Lötloch).
- 18.12. 23:15 (Stefan): v0.4 – J1 JST XH 2,5 mm THT (B5B-XH-A, stehend, unten) statt JST GH SMD; Pinbelegung unverändert (1 GND, 2 +5V, 3 DIN, 4 DOUT, 5 Taster).
- 19.12. (Stefan): Platinendicke 1,2 mm fest im Layout (BoardThickness, steht in der Gerber-Job-Datei); bei JLCPCB im Formular «PCB Thickness 1.2» wählen.
- 01.01.2027 (Stefan): Version 1.0 = erste bestellte Fassung (Druck «SJ@JX RGB v1.0»), Gerber-ZIP `Arcade-Joystick-RGB-Taster-Platine-v1.0.zip`.
