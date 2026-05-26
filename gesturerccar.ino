#include <WiFi.h>

// =========================
// WIFI SETTINGS
// =========================

const char* ssid = "QUILAVA";
const char* password = "00000000";

// =========================
// SERVER
// =========================

WiFiServer server(80);

// =========================
// MOTOR PINS
// =========================

#define IN1 27
#define IN2 26
#define IN3 25
#define IN4 33

// =========================
// SETUP
// =========================

void setup() {

  Serial.begin(115200);

  // Motor pins
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  // Stop motors initially
  stopCar();

  // Connect WiFi
  WiFi.begin(ssid, password);

  Serial.print("Connecting");

  while (WiFi.status() != WL_CONNECTED) {

    delay(500);
    Serial.print(".");
  }

  Serial.println("");
  Serial.println("WiFi Connected");

  // Print IP
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());

  // Start server
  server.begin();

  Serial.println("Server Started");
}

// =========================
// MOTOR FUNCTIONS
// =========================

void forward() {

  Serial.println("FORWARD");

  // LEFT MOTOR FORWARD
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  // RIGHT MOTOR FORWARD
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void backward() {

  Serial.println("BACKWARD");

  // LEFT MOTOR BACKWARD
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  // RIGHT MOTOR BACKWARD
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void left() {

  Serial.println("LEFT");

  // LEFT MOTOR BACKWARD
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  // RIGHT MOTOR FORWARD
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void right() {

  Serial.println("RIGHT");

  // LEFT MOTOR FORWARD
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  // RIGHT MOTOR BACKWARD
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void stopCar() {

  Serial.println("STOP");

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

// =========================
// MAIN LOOP
// =========================

void loop() {

  WiFiClient client = server.available();

  if (client) {

    Serial.println("Client Connected");

    String command = "";

    unsigned long timeout = millis();

    while (client.connected() &&
           millis() - timeout < 1000) {

      while (client.available()) {

        char c = client.read();

        command += c;

        timeout = millis();
      }
    }

    command.trim();

    Serial.print("Received: ");
    Serial.println(command);

    // =========================
    // COMMAND HANDLING
    // =========================

    if (command == "FORWARD") {
      forward();
    }

    else if (command == "BACKWARD") {
      backward();
    }

    else if (command == "LEFT") {
      left();
    }

    else if (command == "RIGHT") {
      right();
    }

    else {
      stopCar();
    }

    client.stop();

    Serial.println("Client Disconnected");
  }
}