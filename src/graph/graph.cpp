#include "graph/graph.h"
#include <unordered_set>
#include <stack>

void Graph::addNode(const Node& node)
{
    nodes.insert_or_assign(node.id, node);

    // ensure adjacency exists
    adjacency.emplace(node.id, std::vector<Edge>{});
}

void Graph::addEdge(const Edge& edge)
{
    // optional safety check
    if (!hasNode(edge.source) || !hasNode(edge.target))
        return;

    adjacency[edge.source].push_back(edge);

    if (edge.type == EdgeType::SHARES_DEVICE)
    {
        deviceToAccounts[edge.target].push_back(edge.source);
        accountToDevices[edge.source].push_back(edge.target);
    }
}

size_t Graph::degree(NodeID nodeId) const
{
    auto it = adjacency.find(nodeId);
    if (it == adjacency.end())
        return 0;

    return it->second.size();
}

size_t Graph::sharedDeviceCount(NodeID deviceId) const
{
    auto it = deviceToAccounts.find(deviceId);
    if (it == deviceToAccounts.end())
        return 0;

    return it->second.size();
}

const std::vector<Edge>& Graph::getNeighbors(NodeID nodeId) const
{
    static std::vector<Edge> empty;

    auto it = adjacency.find(nodeId);
    if (it == adjacency.end())
        return empty;

    return it->second;
}

bool Graph::hasNode(NodeID nodeId) const
{
    return nodes.find(nodeId) != nodes.end();
}

// Helper DFS
void Graph::dfs(NodeID start,
                std::unordered_set<NodeID>& visited,
                std::vector<NodeID>& cluster)
{
    std::stack<NodeID> stack;
    stack.push(start);

    while (!stack.empty())
    {
        NodeID current = stack.top();
        stack.pop();

        if (visited.count(current))
            continue;

        visited.insert(current);
        cluster.push_back(current);

        // traverse via devices
        for (auto device : accountToDevices[current])
        {
            for (auto acc : deviceToAccounts[device])
            {
                if (!visited.count(acc))
                    stack.push(acc);
            }
        }
    }
}

// Main Function
std::vector<std::vector<NodeID>> Graph::findFraudClusters()
{
    std::unordered_set<NodeID> visited;
    std::vector<std::vector<NodeID>> clusters;

    for (const auto& [nodeId, node] : nodes)
    {
        if (node.type != NodeType::ACCOUNT)
            continue;

        if (visited.count(nodeId))
            continue;

        std::vector<NodeID> cluster;
        dfs(nodeId, visited, cluster);

        if (cluster.size() > 1)
            clusters.push_back(cluster);
    }

    return clusters;
}

AccountFeatures Graph::extractFeatures(NodeID nodeId)
{
    AccountFeatures f{};
    f.nodeId = nodeId;

    // 1. Degree (basic connectivity)
    f.degree = (float)degree(nodeId);

    // 2. Device count
    f.deviceCount = (float)accountToDevices[nodeId].size();

    // 3. Cluster size (fraud ring size)
    auto clusters = findFraudClusters();

    f.clusterSize = 1;

    for (auto& c : clusters)
    {
        for (auto id : c)
        {
            if (id == nodeId)
            {
                f.clusterSize = (float)c.size();
                break;
            }
        }
    }

    return f;
}

Dataset Graph::buildDataset()
{
    size_t n = nodes.size();

    Dataset ds{
        Tensor(n, 4),   // 4 features per node
        Tensor(n, n)    // adjacency matrix (simplified)
    };

    std::unordered_map<NodeID, size_t> indexMap;
    size_t idx = 0;

    // assign matrix indices
    for (auto& [id, node] : nodes)
    {
        indexMap[id] = idx++;
    }

    // build feature matrix
    idx = 0;
    for (auto& [id, node] : nodes)
    {
        auto f = extractFeatures(id);

        ds.nodeFeatures.at(idx, 0) = f.degree;
        ds.nodeFeatures.at(idx, 1) = f.deviceCount;
        ds.nodeFeatures.at(idx, 2) = f.clusterSize;
        ds.nodeFeatures.at(idx, 3) = f.riskScore;

        idx++;
    }

    // build adjacency matrix
    for (auto& [src, edges] : adjacency)
    {
        for (auto& e : edges)
        {
            size_t i = indexMap[e.source];
            size_t j = indexMap[e.target];

            ds.adjacency.at(i, j) = 1.0f;
        }
    }

    return ds;
}
