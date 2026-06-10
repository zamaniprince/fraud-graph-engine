#pragma once
#include <cstdint>

enum class EdgeType
{
    TRANSFER,
    LOGIN,
    OWNS,
    SHARES_DEVICE
};

struct Edge
{
    uint64_t source;
    uint64_t target;
    EdgeType type;
    uint64_t timestamp;

    Edge(uint64_t s, uint64_t t, EdgeType type_, uint64_t ts)
        : source(s), target(t), type(type_), timestamp(ts) {}
};