const unsigned long BAUDIOS = 9600;
const unsigned long PERIODO_MS = 10;   // Frecuencia nominal: 10 Hz
const uint8_t PIN_POT = A0;

unsigned long proximoMs = 0;

void setup() {
  Serial.begin(BAUDIOS);                // UART 8N1
  Serial.println(F("# t_ms,A0"));       // 
  proximoMs = millis();
}

void loop() {
  unsigned long ahora = millis();
  if ((long)(ahora - proximoMs) >= 0) {
    proximoMs += PERIODO_MS;
    int lecturaCruda = analogRead(PIN_POT); // 0 a 1023 (10 bits)

    Serial.print(ahora);
    Serial.print(',');
    Serial.println(lecturaCruda);
  }
}
