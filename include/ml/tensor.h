#pragma once

#include <vector>

struct Tensor
{
    std::vector<float> data;
    size_t rows;
    size_t cols;

    Tensor(size_t r, size_t c)
        : rows(r), cols(c)
    {
        data.resize(r * c, 0.0f);
    }

    float& at(size_t r, size_t c)
    {
        return data[r * cols + c];
    }
};