/*
 * Solar Tracker — Arduino Firmware
 * ==================================
 * Single-axis solar tracking system with:
 * - Servo motor control for panel orientation
 * - 4× LDR sensors for light intensity measurement
 * - Potentiometer feedback for position verification
 * - Serial command protocol for software integration
 * - PID control mode and manual override
 * 
 * Hardware:
 *   - Arduino Uno / Nano
 *   - SG90/MG996R Servo Motor (Pin 9)
 *   - 4× LDR sensors (A0-A3)
 *   - 10kΩ Potentiometer (A4) — position feedback
 *   - LM35 Temperature sensor (A5)
 *   
 * Serial Protocol:
 *   Commands:  <CMD:PARAM1:PARAM2>
 *   Response:  {"status":"ok", ...}  (JSON)
 *   Telemetry: [TELEM:angle=X,ldr1=Y,...] (every 500ms in auto mode)
 *   
 * Developed: January 2026
 * Authors: Anmol Raturi, Abhay Bhatt
 */

#include <Servo.h>

// ======================== PIN DEFINITIONS ========================
#define SERVO_PIN       9     // Servo motor PWM
#define LDR_TL_PIN      A0    // LDR Top-Left
#define LDR_TR_PIN      A1    // LDR Top-Right
#define LDR_BL_PIN      A2    // LDR Bottom-Left
#define LDR_BR_PIN      A3    // LDR Bottom-Right
#define POT_PIN         A4    // Position feedback potentiometer
#define TEMP_PIN        A5    // LM35 temperature sensor

// ======================== CONSTANTS ========================
#define SERIAL_BAUD     9600
#define SERVO_MIN       0     // Minimum angle (degrees)
#define SERVO_MAX       180   // Maximum angle (degrees)
#define LDR_THRESHOLD   30    // Minimum difference to trigger movement
#define TELEMETRY_INTERVAL 500 // ms between telemetry broadcasts
#define PID_INTERVAL    100   // ms between PID updates
#define CMD_BUFFER_SIZE 64    // Serial command buffer size

// ======================== GLOBALS ========================
Servo panelServo;

// Current state
float currentAngle = 90.0;     // Current servo angle
float targetAngle = 90.0;      // Target angle from software
bool autoMode = false;          // Auto tracking mode
bool emergencyStop = false;     // Emergency stop flag

// Sensor readings
int ldr_tl, ldr_tr, ldr_bl, ldr_br;
int potValue;
float temperature;

// PID parameters (updatable from software)
float Kp = 0.5;
float Ki = 0.1;
float Kd = 0.05;
float pidIntegral = 0.0;
float pidLastError = 0.0;

// Timing
unsigned long lastTelemetry = 0;
unsigned long lastPID = 0;

// Serial command buffer
char cmdBuffer[CMD_BUFFER_SIZE];
int cmdIndex = 0;
bool cmdStarted = false;

// ======================== SETUP ========================
void setup() {
    Serial.begin(SERIAL_BAUD);
    
    // Initialize servo
    panelServo.attach(SERVO_PIN);
    panelServo.write(90);  // Start at center position
    
    // Initialize analog pins
    pinMode(LDR_TL_PIN, INPUT);
    pinMode(LDR_TR_PIN, INPUT);
    pinMode(LDR_BL_PIN, INPUT);
    pinMode(LDR_BR_PIN, INPUT);
    pinMode(POT_PIN, INPUT);
    pinMode(TEMP_PIN, INPUT);
    
    // Startup message
    delay(500);
    Serial.println("{\"status\":\"ok\",\"message\":\"Solar Tracker v1.0 Ready\",\"firmware\":\"SolarTracker v1.0\"}");
}

// ======================== MAIN LOOP ========================
void loop() {
    // Read sensors
    readSensors();
    
    // Process serial commands
    processSerial();
    
    // Auto tracking with PID
    if (autoMode && !emergencyStop) {
        unsigned long now = millis();
        if (now - lastPID >= PID_INTERVAL) {
            autoTrack();
            lastPID = now;
        }
    }
    
    // Telemetry broadcast
    if (autoMode) {
        unsigned long now = millis();
        if (now - lastTelemetry >= TELEMETRY_INTERVAL) {
            sendTelemetry();
            lastTelemetry = now;
        }
    }
    
    delay(10);
}

// ======================== SENSOR READING ========================
void readSensors() {
    ldr_tl = analogRead(LDR_TL_PIN);
    ldr_tr = analogRead(LDR_TR_PIN);
    ldr_bl = analogRead(LDR_BL_PIN);
    ldr_br = analogRead(LDR_BR_PIN);
    potValue = analogRead(POT_PIN);
    
    // LM35: 10mV per °C
    int tempRaw = analogRead(TEMP_PIN);
    temperature = (tempRaw * 5.0 / 1024.0) * 100.0;
}

// ======================== AUTO TRACKING (LDR-based) ========================
void autoTrack() {
    // Calculate average for each side
    int avgLeft = (ldr_tl + ldr_bl) / 2;
    int avgRight = (ldr_tr + ldr_br) / 2;
    
    // Error: difference between left and right (positive = move right)
    float error = (float)(avgLeft - avgRight);
    
    // Only move if difference exceeds threshold
    if (abs(error) < LDR_THRESHOLD) {
        pidIntegral = 0;  // Reset integral when balanced
        return;
    }
    
    // PID calculation
    float dt = PID_INTERVAL / 1000.0;
    
    pidIntegral += error * dt;
    pidIntegral = constrain(pidIntegral, -500, 500);  // Anti-windup
    
    float derivative = (error - pidLastError) / dt;
    pidLastError = error;
    
    float output = Kp * error + Ki * pidIntegral + Kd * derivative;
    
    // Scale output to angle change (damped)
    float angleChange = output * 0.01;
    angleChange = constrain(angleChange, -2.0, 2.0);  // Max 2° per step
    
    // Update target
    targetAngle = currentAngle + angleChange;
    targetAngle = constrain(targetAngle, SERVO_MIN, SERVO_MAX);
    
    // Move servo
    moveServo(targetAngle);
}

// ======================== SERVO CONTROL ========================
void moveServo(float angle) {
    if (emergencyStop) return;
    
    angle = constrain(angle, SERVO_MIN, SERVO_MAX);
    currentAngle = angle;
    panelServo.write((int)angle);
}

// ======================== SERIAL PROTOCOL ========================
void processSerial() {
    while (Serial.available()) {
        char c = Serial.read();
        
        if (c == '<') {
            cmdIndex = 0;
            cmdStarted = true;
            memset(cmdBuffer, 0, CMD_BUFFER_SIZE);
        }
        else if (c == '>' && cmdStarted) {
            cmdStarted = false;
            executeCommand(cmdBuffer);
        }
        else if (cmdStarted && cmdIndex < CMD_BUFFER_SIZE - 1) {
            cmdBuffer[cmdIndex++] = c;
        }
    }
}

void executeCommand(char* cmd) {
    // Parse command and parameters
    char* token = strtok(cmd, ":");
    if (token == NULL) return;
    
    String command = String(token);
    
    // Collect parameters
    String params[5];
    int paramCount = 0;
    while ((token = strtok(NULL, ":")) != NULL && paramCount < 5) {
        params[paramCount++] = String(token);
    }
    
    // ---- PING ----
    if (command == "PING") {
        Serial.println("{\"status\":\"ok\",\"message\":\"pong\",\"firmware\":\"SolarTracker v1.0\"}");
    }
    // ---- SET_ANGLE ----
    else if (command == "SET_ANGLE") {
        if (paramCount >= 1) {
            float angle = params[0].toFloat();
            if (!emergencyStop) {
                targetAngle = angle;
                moveServo(angle);
                Serial.print("{\"status\":\"ok\",\"target\":");
                Serial.print(targetAngle, 1);
                Serial.println(",\"reached\":true}");
            } else {
                Serial.println("{\"status\":\"error\",\"message\":\"Emergency stop active\"}");
            }
        }
    }
    // ---- GET_POSITION ----
    else if (command == "GET_POSITION") {
        // Use potentiometer for actual position feedback
        float actualAngle = map(potValue, 0, 1023, SERVO_MIN, SERVO_MAX);
        Serial.print("{\"status\":\"ok\",\"position\":");
        Serial.print(currentAngle, 2);
        Serial.print(",\"feedback\":");
        Serial.print(actualAngle, 2);
        Serial.println("}");
    }
    // ---- GET_SENSORS ----
    else if (command == "GET_SENSORS") {
        Serial.print("{\"status\":\"ok\",\"sensors\":{");
        Serial.print("\"ldr1\":"); Serial.print(ldr_tl);
        Serial.print(",\"ldr2\":"); Serial.print(ldr_tr);
        Serial.print(",\"ldr3\":"); Serial.print(ldr_bl);
        Serial.print(",\"ldr4\":"); Serial.print(ldr_br);
        Serial.print(",\"potentiometer\":"); Serial.print(potValue);
        Serial.print(",\"temperature\":"); Serial.print(temperature, 1);
        Serial.println("}}");
    }
    // ---- SET_MODE ----
    else if (command == "SET_MODE") {
        if (paramCount >= 1) {
            if (params[0] == "auto") {
                autoMode = true;
                emergencyStop = false;
                pidIntegral = 0;
                pidLastError = 0;
            } else {
                autoMode = false;
            }
            Serial.print("{\"status\":\"ok\",\"mode\":\"");
            Serial.print(autoMode ? "auto" : "manual");
            Serial.println("\"}");
        }
    }
    // ---- HOME ----
    else if (command == "HOME") {
        emergencyStop = false;
        autoMode = false;
        targetAngle = 90;
        moveServo(90);
        Serial.println("{\"status\":\"ok\",\"position\":90.0}");
    }
    // ---- SET_PID ----
    else if (command == "SET_PID") {
        if (paramCount >= 3) {
            Kp = params[0].toFloat();
            Ki = params[1].toFloat();
            Kd = params[2].toFloat();
            pidIntegral = 0;
            pidLastError = 0;
            Serial.print("{\"status\":\"ok\",\"pid\":{\"kp\":");
            Serial.print(Kp, 3);
            Serial.print(",\"ki\":");
            Serial.print(Ki, 3);
            Serial.print(",\"kd\":");
            Serial.print(Kd, 3);
            Serial.println("}}");
        }
    }
    // ---- STOP ----
    else if (command == "STOP") {
        emergencyStop = true;
        autoMode = false;
        Serial.println("{\"status\":\"ok\",\"message\":\"Emergency stop activated\"}");
    }
    // ---- UNKNOWN ----
    else {
        Serial.print("{\"status\":\"error\",\"message\":\"Unknown command: ");
        Serial.print(command);
        Serial.println("\"}");
    }
}

// ======================== TELEMETRY ========================
void sendTelemetry() {
    Serial.print("[TELEM:angle=");
    Serial.print(currentAngle, 1);
    Serial.print(",target=");
    Serial.print(targetAngle, 1);
    Serial.print(",ldr1=");
    Serial.print(ldr_tl);
    Serial.print(",ldr2=");
    Serial.print(ldr_tr);
    Serial.print(",ldr3=");
    Serial.print(ldr_bl);
    Serial.print(",ldr4=");
    Serial.print(ldr_br);
    Serial.print(",pot=");
    Serial.print(potValue);
    Serial.print(",temp=");
    Serial.print(temperature, 1);
    Serial.print(",mode=");
    Serial.print(autoMode ? "auto" : "manual");
    Serial.println("]");
}
