#include <iostream>
#include "../include/graph/graph.h"
#include "../include/risk/risk_engine.h"

int main()
{
    Graph g;

    // Fraud-like setup
    g.addNode({1, NodeType::ACCOUNT});
    g.addNode({2, NodeType::ACCOUNT});
    g.addNode({3, NodeType::ACCOUNT});

    g.addNode({100, NodeType::DEVICE});

    g.addEdge({1, 100, EdgeType::SHARES_DEVICE, 0});
    g.addEdge({2, 100, EdgeType::SHARES_DEVICE, 0});
    g.addEdge({3, 100, EdgeType::SHARES_DEVICE, 0});

    auto f = g.extractFeatures(1);

    float risk = computeRisk(f);

    std::cout << "Degree: " << f.degree << std::endl;
    std::cout << "Device Count: " << f.deviceCount << std::endl;
    std::cout << "Cluster Size: " << f.clusterSize << std::endl;
    std::cout << "Risk Score: " << risk << std::endl;

    // Test Dataset Output
    auto dataset = g.buildDataset();

    std::cout << "Node feature matrix:" << std::endl;

    for (size_t i = 0; i < dataset.nodeFeatures.rows; i++)
    {
        for (size_t j = 0; j < dataset.nodeFeatures.cols; j++)
        {
            std::cout << dataset.nodeFeatures.at(i, j) << " ";
        }
        std::cout << std::endl;
    }

    return 0;
}