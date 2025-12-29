#include "VernierLib.h"
#include <EEPROM.h>
#include <SPI.h>

VernierLib Vernier;

float sensorReading;
unsigned long lastReadingTime = 0;
unsigned long interval = 10; // Default interval in ms
const int intervalEEPROMAddress = 0;

String inputString = "";
bool inputComplete = false;

/*
 * Werte kommen von der Vernier Seite um den Sensor manuell zu kalibrieren
 */
float rawCount;       // 0–1023 ADC-Wert
float voltage;        // 0–5V berechnet
float flowRate;       // flow rate in L/s
float slope = 7.8;    // Kalibrierung: L/s pro Volt
float intercept = -17.55; // Kalibrierung: L/s Offset

void writeIntIntoEEPROM (int address, int number) 
{
  EEPROM.write (address, number >> 8);
  EEPROM.write (address + 1, number & 0xFF);
}

int readIntFromEEPROM (int address) 
{
  byte byte1 = EEPROM.read (address);
  byte byte2 = EEPROM.read (address + 1);
  return (byte1 << 8) + byte2;
}

void setup() {
  Serial.begin (115200);
  while (!Serial);
  delay (4000);

  //Vernier.autoID ();
  inputString.reserve (10);

  /*
   * see arduino docu
   */
  pinMode (SS, OUTPUT);
  SPI.begin ();
  SPI.beginTransaction (SPISettings (500000, MSBFIRST, SPI_MODE0));

  int storedInterval = readIntFromEEPROM (intervalEEPROMAddress);
  if (storedInterval > 0) {
    interval = storedInterval;
  }
}

void loop() {
  
  if (millis () - lastReadingTime >= interval) {
    lastReadingTime = millis ();

    /*
     * see Vernier docu, analoge flowrate berechnung
     */
    rawCount = analogRead (A0);               // analoges Signal vom Sensor
    voltage = rawCount / 1023.0 * 5.0;        // umwandlung in Spannung
    flowRate = slope * voltage + intercept;   // Flussrate
    sensorReading = flowRate;

    //sensorReading = Vernier.readSensor();
    Serial.println (sensorReading);

    sendFloatOverSPI (sensorReading);
  }

  while (Serial.available ()) 
  {
    char inChar = (char) Serial.read ();
    if (isDigit (inChar)) 
    {
      inputString += inChar;
    } else if (inChar == '\n') 
    {
      inputComplete = true;
    }
  }

  if (inputComplete) 
  {
    unsigned long newInterval = inputString.toInt ();
    if (newInterval > 0) 
    {
      interval = newInterval;
      writeIntIntoEEPROM (intervalEEPROMAddress, interval);
    }
    inputString = "";
    inputComplete = false;
  }
}

/*
 * see Arduino docu, SPI
 */
void sendFloatOverSPI (float value) 
{
  byte* data = (byte*) &value;
  SPI.transfer (0xAA); // startbyte
  for (int i = 0; i < 4; i++) SPI.transfer (data[i]);
}
