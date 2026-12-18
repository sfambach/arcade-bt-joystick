// SK6812 chain in the buttons: idle colours, press feedback, global current limit.
#pragma once
#include "inputs.h"

void ledsBegin();
void ledsUpdate(const InputState &in, bool linked, float batteryPercent);
