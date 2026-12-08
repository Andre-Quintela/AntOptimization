using AntOptimization.Domain.Algorithms;
using AntOptimization.Domain.Interfaces;

namespace AntOptimization.Services;

public class AntColonyOptimizationService : IAntColonyOptimizationService
{
    public (List<int> BestTour, double BestDistance) Optimize(
        double[,] distanceMatrix, int? startCity = null, ACOParameters? parameters = null)
    {
        var engine = new ACOEngine(parameters ?? DefaultFor(distanceMatrix));
        return engine.Solve(distanceMatrix, startCity);
    }

    public (List<int> BestTour, double BestDistance, List<IterationSnapshot> History) OptimizeWithHistory(
        double[,] distanceMatrix, int? startCity = null, ACOParameters? parameters = null)
    {
        var engine = new ACOEngine(parameters ?? DefaultFor(distanceMatrix));
        return engine.SolveWithHistory(distanceMatrix, startCity);
    }

    /// <summary>
    /// Chosen by instance size: the tuned configuration up to 15 points and the literature defaults
    /// above it. The tuning was selected on instances of 5 to 15 points and does not survive
    /// extrapolation — at 50 points it reaches a gap of 11.54% against 2.69% for the defaults — so
    /// applying it unconditionally would make the application worse for a user who drops 30 or 50
    /// points on the map. See <see cref="ACOParameters.ForInstanceSize"/>.
    /// </summary>
    private static ACOParameters DefaultFor(double[,] distanceMatrix) =>
        ACOParameters.ForInstanceSize(distanceMatrix.GetLength(0));
}
