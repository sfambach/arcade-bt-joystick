// t11_cpld: CPLD add-on board 0.3. Reads the JTAG IDCODE (which CPLD is fitted) and programs it from an SVF
// file in LittleFS (upload test/data/cpld.svf with: pio run -e t11_cpld -t uploadfs).
// Serial commands: i = IDCODE, p = program /cpld.svf. Retro outputs afterwards: t06_retro / t10_retro_live.
#include <Arduino.h>
#include <LittleFS.h>
#include <vector>
#include "config.h"

static const uint8_t TCK = 35, TMS = 36, TDI = 37, TDO = 38;   // J11 pins 11-14 (CPLD board 0.3)

enum Tap { RESET, IDLE, DRPAUSE, IRPAUSE };
static Tap tap = RESET;
static Tap endIr = IDLE, endDr = IDLE;

static bool clock(bool tms, bool tdi) {
  digitalWrite(TMS, tms);
  digitalWrite(TDI, tdi);
  delayMicroseconds(1);
  bool out = digitalRead(TDO);   // TDO changes on the falling edge, sample before the rising edge
  digitalWrite(TCK, HIGH);
  delayMicroseconds(1);
  digitalWrite(TCK, LOW);
  return out;
}

static void tms(const char *bits) { for (const char *b = bits; *b; b++) clock(*b == '1', false); }

static void gotoState(Tap s) {
  if (s == tap) return;
  if (s == RESET) { tms("11111"); tap = RESET; return; }
  if (tap == RESET) tms("0");
  else if (tap == DRPAUSE || tap == IRPAUSE) tms("110");   // exit2, update, idle
  tap = IDLE;
  if (s == DRPAUSE) tms("1010");
  if (s == IRPAUSE) tms("11010");
  tap = s;
}

// Shifts n bits LSB first; data/out are little-endian byte arrays. Ends in the given stable state.
static void shift(bool ir, uint32_t n, const uint8_t *data, uint8_t *out, Tap end) {
  gotoState(IDLE);
  tms(ir ? "1100" : "100");
  for (uint32_t i = 0; i < n; i++) {
    bool bit = data ? (data[i / 8] >> (i % 8)) & 1 : 0;
    bool o = clock(i == n - 1, bit);
    if (out) { if (o) out[i / 8] |= 1 << (i % 8); else out[i / 8] &= ~(1 << (i % 8)); }
  }
  // now in EXIT1
  if (end == IDLE) { tms("10"); tap = IDLE; }
  else { tms("0"); tap = ir ? IRPAUSE : DRPAUSE; }
  if (end == RESET) gotoState(RESET);
}

static uint32_t idcode() {
  gotoState(RESET);   // after reset the IDCODE register is selected
  uint8_t out[4] = {0};
  shift(false, 32, nullptr, out, IDLE);
  return out[0] | out[1] << 8 | out[2] << 16 | (uint32_t)out[3] << 24;
}

static void printId() {
  uint32_t id = idcode();
  const char *who = (id & 0xFFF) == 0x0DD ? "Altera (EPM3064A?)" : (id & 0xFFF) == 0x093 ? "Xilinx (XC9572XL?)" : "unknown / no chip";
  Serial.printf("IDCODE 0x%08lX  %s\n", (unsigned long)id, who);
}

// --- SVF player -------------------------------------------------------------------------------
struct Scan { uint32_t len = 0; std::vector<uint8_t> tdi, tdo, mask; };
static Scan sir, sdr;

static bool hexToBits(const String &hex, uint32_t len, std::vector<uint8_t> &v) {
  v.assign((len + 7) / 8, 0);
  int bit = 0;
  for (int i = hex.length() - 1; i >= 0 && bit < (int)len; i--) {
    char c = hex[i];
    int d = isdigit(c) ? c - '0' : (toupper(c) - 'A' + 10);
    if (d < 0 || d > 15) return false;
    for (int k = 0; k < 4 && bit < (int)len; k++, bit++) if (d & (1 << k)) v[bit / 8] |= 1 << (bit % 8);
  }
  return true;
}

static Tap stateOf(const String &s) {
  if (s == "RESET") return RESET;
  if (s == "DRPAUSE") return DRPAUSE;
  if (s == "IRPAUSE") return IRPAUSE;
  return IDLE;
}

// One SVF statement, already upper-case and with spaces; returns false on a TDO mismatch or an error.
static bool run(const String &st, uint32_t lineNo) {
  std::vector<String> w;
  int i = 0;
  while (i < (int)st.length()) {
    while (i < (int)st.length() && st[i] == ' ') i++;
    if (i >= (int)st.length()) break;
    if (st[i] == '(') { int j = st.indexOf(')', i); String h = st.substring(i + 1, j); h.replace(" ", ""); w.push_back(h); i = j + 1; continue; }
    int j = st.indexOf(' ', i); if (j < 0) j = st.length();
    w.push_back(st.substring(i, j)); i = j;
  }
  if (w.empty()) return true;
  const String &cmd = w[0];
  if (cmd == "SIR" || cmd == "SDR") {
    Scan &s = cmd == "SIR" ? sir : sdr;
    uint32_t len = w[1].toInt();
    if (len != s.len) { s.len = len; s.tdi.clear(); s.tdo.clear(); s.mask.assign((len + 7) / 8, 0xFF); }
    bool check = false;
    for (size_t k = 2; k + 1 < w.size(); k += 2) {
      if (w[k] == "TDI") hexToBits(w[k + 1], len, s.tdi);
      else if (w[k] == "TDO") { hexToBits(w[k + 1], len, s.tdo); check = true; }
      else if (w[k] == "MASK") hexToBits(w[k + 1], len, s.mask);
    }
    if (s.tdi.size() != (len + 7) / 8) s.tdi.assign((len + 7) / 8, 0);
    std::vector<uint8_t> out((len + 7) / 8, 0);
    shift(cmd == "SIR", len, s.tdi.data(), out.data(), cmd == "SIR" ? endIr : endDr);
    if (check)
      for (uint32_t b = 0; b < len; b++) {
        bool m = (s.mask[b / 8] >> (b % 8)) & 1;
        if (m && ((out[b / 8] ^ s.tdo[b / 8]) >> (b % 8) & 1)) {
          Serial.printf("line %lu: TDO mismatch at bit %lu\n", (unsigned long)lineNo, (unsigned long)b);
          return false;
        }
      }
    return true;
  }
  if (cmd == "RUNTEST") {
    size_t k = 1;
    Tap runState = IDLE;
    if (k < w.size() && !isdigit(w[k][0])) runState = stateOf(w[k++]);
    gotoState(runState);
    uint32_t clocks = 0; float sec = 0;
    for (; k + 1 < w.size(); k += 2) {
      if (w[k + 1] == "TCK") clocks = w[k].toFloat();
      else if (w[k + 1] == "SEC") sec = max(sec, w[k].toFloat());
      else if (w[k] == "ENDSTATE") { runState = stateOf(w[k + 1]); }
    }
    for (uint32_t c = 0; c < clocks; c++) clock(false, false);
    if (sec > 0) delay((uint32_t)(sec * 1000) + 1);
    gotoState(runState);
    return true;
  }
  if (cmd == "STATE") { for (size_t k = 1; k < w.size(); k++) gotoState(stateOf(w[k])); return true; }
  if (cmd == "ENDIR") { endIr = stateOf(w[1]); return true; }
  if (cmd == "ENDDR") { endDr = stateOf(w[1]); return true; }
  if (cmd == "FREQUENCY" || cmd == "TRST") return true;
  if (cmd == "HIR" || cmd == "HDR" || cmd == "TIR" || cmd == "TDR") {
    if (w[1].toInt() != 0) { Serial.printf("line %lu: %s with length > 0 not supported\n", (unsigned long)lineNo, cmd.c_str()); return false; }
    return true;
  }
  Serial.printf("line %lu: unknown statement %s\n", (unsigned long)lineNo, cmd.c_str());
  return false;
}

static void program(const char *path) {
  File f = LittleFS.open(path, "r");
  if (!f) { Serial.printf("%s not found - upload it with: pio run -e t11_cpld -t uploadfs\n", path); return; }
  Serial.printf("programming from %s (%u bytes)\n", path, (unsigned)f.size());
  String st;
  uint32_t line = 1, statements = 0, t0 = millis();
  bool comment = false, ok = true;
  while (f.available() && ok) {
    char c = f.read();
    if (c == '\n') { line++; comment = false; st += ' '; continue; }
    if (comment || c == '\r') continue;
    if (c == '!' || (c == '/' && f.peek() == '/')) { comment = true; continue; }
    if (c == ';') {
      st.toUpperCase();
      st.replace("\t", " ");
      ok = run(st, line);
      st = "";
      if (++statements % 200 == 0) Serial.printf("  %lu statements\n", (unsigned long)statements);
      continue;
    }
    st += c;
  }
  f.close();
  gotoState(RESET);
  Serial.printf("%s after %lu statements, %lu ms\n", ok ? "DONE" : "FAILED", (unsigned long)statements, (unsigned long)(millis() - t0));
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(TCK, OUTPUT); pinMode(TMS, OUTPUT); pinMode(TDI, OUTPUT); pinMode(TDO, INPUT_PULLUP);
  digitalWrite(TCK, LOW);
  LittleFS.begin(true);
  Serial.println("\n== t11_cpld == i: IDCODE, p: program /cpld.svf");
  printId();
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  if (c == 'i') printId();
  if (c == 'p') { printId(); program("/cpld.svf"); printId(); }
}
