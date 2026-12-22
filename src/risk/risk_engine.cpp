#include "risk/risk_engine.h"

float computeRisk(const AccountFeatures& f)
{
    float score = 0;

    // connectivity risk
    score += f.degree * 2.0f;

    // device sharing risk
    score += f.deviceCount * 10.0f;

    // cluster risk (very important)
    score += f.clusterSize * 5.0f;

    // normalization cap
    if (score > 100.0f)
        score = 100.0f;

    return score;
}
