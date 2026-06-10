#include "graphsage.h"
#include <cmath>
#include <cstdlib>
#include "activations.h"

GraphSAGE::GraphSAGE(size_t inputDim, size_t outputDim)
    : W(inputDim, outputDim)
{
    // simple random init
    for (auto& v : W.data)
    {
        v = ((float)rand() / RAND_MAX) * 0.1f;
    }
}