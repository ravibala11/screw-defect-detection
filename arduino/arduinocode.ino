#include <Servo.h>

Servo myServo;

// Pin definitions
const int servoPin = 9;
const int irPin = 2;

// To avoid sending OBJECT continuously
bool objectDetected = false;

void setup()
{
  Serial.begin(9600);

  pinMode(irPin, INPUT);

  myServo.attach(servoPin);

  // Keep the servo at the center position initially
  myServo.write(90);
}

void loop()
{
  // Check whether the IR sensor detects a screw
  if (digitalRead(irPin) == LOW)
  {
    if (!objectDetected)
    {
      Serial.println("OBJECT");
      objectDetected = true;
      delay(500);
    }
  }
  else
  {
    // Reset when the screw is removed
    objectDetected = false;
  }


  // Check whether Python has sent any data
  if (Serial.available() > 0)
  {
    char data = Serial.read();

    // Good Screw
    if (data == 'G')
    {
      Serial.println("GOOD SCREW");

      myServo.write(0);
      delay(1500);

      // Return to center
      myServo.write(90);
      delay(500);
    }

    // Defective Screw
    else if (data == 'D')
    {
      Serial.println("DEFECTIVE SCREW");

      myServo.write(180);
      delay(1500);

      // Return to center
      myServo.write(90);
      delay(500);
    }
  }
}