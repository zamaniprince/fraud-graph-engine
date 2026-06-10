#pragma once

#include "../ml/tensor.h"
#include "../features/account_features.h"

struct Dataset
{
    Tensor nodeFeatures;
    Tensor adjacency; // simplified for now
};