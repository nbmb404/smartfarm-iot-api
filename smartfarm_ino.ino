#include <DHT.h>

DHT dht(2, DHT11);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  int h = dht.readHumidity();
  int t = dht.readTemperature();

  // JSON 형식으로 출력
  Serial.print("{\"temp\": ");
  Serial.print(t);
  Serial.print(", \"humidity\": ");
  Serial.print(h);
  Serial.println("}");

  delay(1000);
}