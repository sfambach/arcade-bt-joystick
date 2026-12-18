// Battery measurement and IP5306 keep-alive.
#pragma once

void powerBegin();
void powerLoop();
float batteryVolts();
float batteryPercent();
