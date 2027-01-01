# Retro-Zusatzplatine CPLD 0.3 (Arcade-Joystick, fambach.net/?p=10364)

Ersetzt 2× 74HC595 + 3× 74LVC07A durch **einen** CPLD. Gleiche Stecker wie Zusatzplatine 0.2 (J1 2×10 zur
Hauptplatine, J2 2×10 Retro-Port), gleiche Firmware.

- Entscheidungen (Stefan 18.12.2026): EPM3064ATC44 aus dem Lager, SMD ohne Sockel (wie RGBtoHDMI).
  Alternativ XC9572XL-VQ44 als U2 auf der Rückseite an derselben Stelle – **nur einen bestücken**
  (Ausweichteil bei Lieferengpass).
- Pinbelegung EPM3064ATC44: Quartus-Pin-Datei aus Yftul/ps-2-mouse-to-isa-replica (BIN/uart_isa.pin).
  XC9572XL-VQ44: prjcombine (xc9500/devices/xc9572xl, Spalte vq44).
- 5 V: Eingänge beider Chips 5-V-fest, RP1–16 als Open Drain (Host zieht hoch). Open Drain an 5 V
  laut Datenblatt/Forum, **auf der Platine ungeprüft**.
- JTAG vom ESP: IO35 TCK, IO36 TMS, IO37 TDI, IO38 TDO (J1 Pin 11–14). J3 = USB-Blaster-Belegung
  (1 TCK, 2 GND, 3 TDO, 4 3V3, 5 TMS, 9 TDI, 10 GND) als Rückfall. Pull-ups: TCK 1k nach GND, TMS/TDI 10k.
- Rückkanal: RX1/RX2 vom Host direkt in den CPLD, der gibt sie mit 3,3 V an den ESP (kein Teiler).
- Logik und Pin-Dateien: `cpld/` im Repo (retro_port.v, epm3064a.qsf, xc9572xl.ucf).
- Erzeugen: `sh hauptplatine/generator/route_cpld.sh`, `sh hauptplatine/generator/fertigung_cpld.sh`.
- 01.01.2027 (Stefan): Version 1.0 = erste bestellte Fassung. Gerber-ZIP heißt jetzt nach Platine + Version (z. B. `Arcade-Joystick-…-v1.0.zip`), damit die Logistik eine JLCPCB-Bestellung der Revision zuordnen kann. Sonst keine Änderung.
