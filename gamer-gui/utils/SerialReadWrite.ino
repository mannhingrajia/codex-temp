
#include <Servo.h>
Servo CDA;
char var;

void setup() {
  // put your setup code here, to run once:
  Serial.begin(9600);
  randomSeed(analogRead(0));
  pinMode(LED_BUILTIN, OUTPUT);
//  CDA.attach(10);
//  CDA.write(180); 
  //attach the Servo
}

void loop() {
  int randNumber = random(300);
  Serial.println(randNumber);
  if(Serial.available() > 0) {
    var = Serial.read();
    if(var == 'a') {
//      CDA.write(180);
        digitalWrite(LED_BUILTIN, HIGH);
    }
    else if(var == 'c') {
//      CDA.write(0);
        digitalWrite(LED_BUILTIN, LOW);
    }
  }

//  Serial.write(randNumber);
  delay(500);
}
