#pragma once
#include <cstdint>

enum class NodeType
{
    USER,
    ACCOUNT,
    DEVICE,
    PHONE,
    IP
};

struct Node
{
    uint64_t id;
    NodeType type;

    Node(uint64_t id_, NodeType type_)
        : id(id_), type(type_) {}
};