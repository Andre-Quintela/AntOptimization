using AntOptimization.Domain.Algorithms;

namespace AntOptimization.Domain.DTOs;

/// <summary>
/// ACO parameters as they travel over the API. Kept separate from <see cref="ACOParameters"/> so the
/// request contract does not depend on the shape of a domain algorithm class.
/// </summary>
public class AcoParametersDto
{
    public double Alpha { get; set; } = 1.0;
    public double Beta { get; set; } = 2.0;
    public int NumberOfAnts { get; set; } = 20;
    public double EvaporationRate { get; set; } = 0.5;
    public int Iterations { get; set; } = 100;

    public ACOParameters ToParameters() => new()
    {
        Alpha = Alpha,
        Beta = Beta,
        NumberOfAnts = NumberOfAnts,
        EvaporationRate = EvaporationRate,
        Iterations = Iterations,
    };

    public static AcoParametersDto From(ACOParameters parameters) => new()
    {
        Alpha = parameters.Alpha,
        Beta = parameters.Beta,
        NumberOfAnts = parameters.NumberOfAnts,
        EvaporationRate = parameters.EvaporationRate,
        Iterations = parameters.Iterations,
    };

    /// <summary>
    /// Why each bound: a negative weight would invert the meaning of pheromone or of the heuristic;
    /// an evaporation rate outside [0, 1] either amplifies the trail without bound or makes it
    /// negative; and the caps keep a single request from pinning the server for minutes, since the
    /// work grows with ants x iterations x n².
    /// </summary>
    public string? Validate()
    {
        if (Alpha < 0 || Beta < 0) return "Alpha and Beta must be greater than or equal to 0.";
        if (EvaporationRate is < 0 or > 1) return "EvaporationRate must be between 0 and 1.";
        if (NumberOfAnts is < 1 or > 200) return "NumberOfAnts must be between 1 and 200.";
        if (Iterations is < 1 or > 2000) return "Iterations must be between 1 and 2000.";
        return null;
    }
}
