float deviceRiskScore(size_t accountCount)
{
    if (accountCount <= 1)
        return 0;

    if (accountCount <= 3)
        return 20;

    if (accountCount <= 10)
        return 60;

    return 100;
}