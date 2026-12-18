// Retro add-on board: inputs as open-drain lines on J2 via 2x 74HC595 + 3x 74LVC07A.
#pragma once
#include "inputs.h"

void retroBegin();
void retroUpdate(const InputState &in);
