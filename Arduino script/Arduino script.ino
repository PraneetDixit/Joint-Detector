#include <math.h>

// Pins
const int S0 = 2, S1 = 3, S2 = 4, S3 = 5, sensorOut = 6;
const int buzzer = 12;

// Calibration Data
float targetR, targetG, targetB;
float stdevR, stdevG, stdevB;
const float threshold = 8.0; 

// Timing for Buzzer Latch
unsigned long alarmStartTime = 0;
const unsigned long alarmDuration = 5000; // 5 seconds
bool isAlarmActive = false;

void setup() {
  pinMode(S0, OUTPUT); pinMode(S1, OUTPUT);
  pinMode(S2, OUTPUT); pinMode(S3, OUTPUT);
  pinMode(sensorOut, INPUT);
  pinMode(buzzer, OUTPUT);

  // 100% Frequency scaling for maximum responsiveness
  digitalWrite(S0, HIGH); digitalWrite(S1, HIGH); 
  
  Serial.begin(115200); 
  Serial.println("--- STARTING 5s CALIBRATION ---");

  unsigned long startTime = millis();
  float sumR = 0, sumG = 0, sumB = 0;
  float sqSumR = 0, sqSumG = 0, sqSumB = 0;
  long n = 0;

  while (millis() - startTime < 5000) {
    int r = readColor(LOW, LOW);
    int g = readColor(HIGH, HIGH);
    int b = readColor(LOW, HIGH);

    sumR += r; sumG += g; sumB += b;
    sqSumR += (float)r * r; sqSumG += (float)g * g; sqSumB += (float)b * b;
    n++;
  }

  targetR = sumR / n; targetG = sumG / n; targetB = sumB / n;
  stdevR = sqrt((sqSumR / n) - (targetR * targetR));
  stdevG = sqrt((sqSumG / n) - (targetG * targetG));
  stdevB = sqrt((sqSumB / n) - (targetB * targetB));

  // Serial.println("--- MONITORING ACTIVE ---");
}

void loop() {
  unsigned long currentTime = millis();

  if (isAlarmActive) {
    // Check if 5 seconds have passed
    if (currentTime - alarmStartTime >= alarmDuration) {
      digitalWrite(buzzer, LOW);
      isAlarmActive = false;
      // Serial.println("Alarm Reset. Resuming detection...");
    }
    // While isAlarmActive is true, we do nothing else (neglect detections)
  } 
  else {
    // NORMAL OPERATION: Fast Sensing
    int r = readColor(LOW, LOW);
    int g = readColor(HIGH, HIGH);
    int b = readColor(LOW, HIGH);

    // Deviation Logic
    bool deviation = (abs(r - targetR) > (threshold * stdevR)) || 
                     (abs(g - targetG) > (threshold * stdevG)) || 
                     (abs(b - targetB) > (threshold * stdevB));

    if (deviation) {
      digitalWrite(buzzer, HIGH);
      alarmStartTime = currentTime;
      isAlarmActive = true;
      
      // Serial.print("!!! FOREIGN COLOR DETECTED !!! R:");
      Serial.println("CRITICAL_TRIGGER");
      // Serial.print(r); Serial.print(" G:"); Serial.print(g); Serial.print(" B:"); Serial.println(b);
    }
  }
}

int readColor(int s2, int s3) {
  digitalWrite(S2, s2);
  digitalWrite(S3, s3);
  // 10ms timeout helps keep the loop tight for high-speed spools
  return pulseIn(sensorOut, LOW, 10000); 
}