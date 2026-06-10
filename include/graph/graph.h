#pragma once

#include <unordered_map>
#include <vector>
#include <unordered_set>

#include "node.h"
#include "edge.h"
#include "../common/types.h"
#include "../features/account_features.h"
#include "../ml/dataset.h"

class Graph
{
public:
    void addNode(const Node& node);
    void addEdge(const Edge& edge);

    size_t degree(NodeID nodeId) const;
    const std::vector<Edge>& getNeighbors(NodeID nodeId) const;

    bool hasNode(NodeID nodeId) const;

    std::vector<NodeID> getAccountsByDevice(NodeID deviceId) const;

    size_t sharedDeviceCount(NodeID deviceId) const;

    std::vector<std::vector<NodeID>> findFraudClusters();

    AccountFeatures extractFeatures(NodeID nodeId);

    Dataset buildDataset();

private:
    void dfs(NodeID start,
             std::unordered_set<NodeID>& visited,
             std::vector<NodeID>& cluster);

    std::unordered_map<NodeID, Node> nodes;

    std::unordered_map<NodeID, std::vector<Edge>> adjacency;

    std::unordered_map<NodeID, std::vector<NodeID>> deviceToAccounts;

    std::unordered_map<NodeID, std::vector<NodeID>> accountToDevices;
};