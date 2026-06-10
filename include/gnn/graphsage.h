#pragma once

#include "../ml/tensor.h"
#include <vector>

class GraphSAGE
{
public:
    GraphSAGE(size_t inputDim, size_t outputDim);

    Tensor forward(const Tensor& nodeFeatures,
                   const Tensor& adjacency);

private:
    Tensor W; // weight matrix
};