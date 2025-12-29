#include <UTFTGLUE.h>
#include <SPI.h>
#include <Fonts/FreeSansBold9pt7b.h>

UTFTGLUE myGLCD(0, A2, A1, A3, A4, A0);

const int screenWidth = 480;
const int screenHeight = 320;
const int padding = 30;

const int graphX = padding;
const int graphY = padding;
const int graphWidth = screenWidth - 2 * padding;
const int graphHeight = screenHeight - 2 * padding;

int currentX = graphX + 1;
int lastY = graphY + graphHeight / 2;

volatile byte buffer[4];
volatile byte index = 0;
volatile bool readingFloat = false;
volatile bool floatReady = false;

// display value range
const float Y_MIN = -3.0;
const float Y_MAX = 3.0;

void setup() {
  myGLCD.InitLCD();
  myGLCD.clrScr();
  myGLCD.fillScr(255, 255, 255);
  myGLCD.setFont(&FreeSansBold9pt7b);
  drawGraphAxis();

  pinMode (MISO, OUTPUT);
  pinMode (10, OUTPUT);      // SS auf LOW halten; weil Verneir shield pin 10 für multiplexer braucht !?!?!?!?!?!
  digitalWrite (10, LOW);
  SPCR |= _BV (SPE);         // SPI docu Arduino prozessor
  SPI.attachInterrupt ();    
}

ISR (SPI_STC_vect) 
{
  byte b = SPDR;

  if (!readingFloat) 
  {
    if (b == 0xAA) // startbyte
    {
      index = 0;
      readingFloat = true;
    }
  } else 
  {
    buffer[index++] = b;
    if (index >= 4) 
    {
      readingFloat = false;
      floatReady = true;
    }
  }
}

void loop() {
  if (floatReady) 
  {
    floatReady = false;
    float value;
    memcpy (&value, (const void*) buffer, 4);
    drawValue (value);
  }
  delay(10);
}

void drawValue (float raw) {
  
  if (raw > Y_MAX) raw = Y_MAX;
  if (raw < Y_MIN) raw = Y_MIN;

  // convert to display coordinates
  float range = Y_MAX - Y_MIN;
  int y = graphY + graphHeight - (int) ((raw - Y_MIN) / range * graphHeight);

  myGLCD.setColor(255, 255, 255);
  myGLCD.drawLine(currentX, graphY + 1, currentX, graphY + graphHeight - 1);

  int yZero = graphY + (int) ((Y_MAX / range) * graphHeight);
  myGLCD.setColor(0, 0, 0);
  myGLCD.drawPixel(currentX, yZero);

  myGLCD.setColor(0, 0, 255);
  myGLCD.drawLine(currentX - 1, lastY, currentX, y);

  lastY = y;
  currentX++;

  if (currentX >= graphX + graphWidth - 1) 
  {
    myGLCD.setColor(255, 255, 255);
    myGLCD.fillRect(graphX + 1, graphY + 1, graphX + graphWidth - 2, graphY + graphHeight - 1);
    drawGraphAxis();
    currentX = graphX + 1;
  }
}

void drawGraphAxis () 
{
  myGLCD.setColor(0, 0, 0);
  myGLCD.drawRect(graphX, graphY, graphX + graphWidth, graphY + graphHeight);

  int yZero = graphY + (int) ((Y_MAX / (Y_MAX - Y_MIN)) * graphHeight);
  myGLCD.drawLine(graphX + 1, yZero, graphX + graphWidth - 1, yZero);

  myGLCD.setFont(&FreeSansBold9pt7b);
  myGLCD.setBackColor(255, 255, 255);
  myGLCD.setColor(0, 0, 0);
  myGLCD.print("L/s", graphX - 29, graphY - 5);
  myGLCD.print("0", graphX - 20, yZero - 6);
}
