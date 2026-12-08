using AntOptimization.Domain.Algorithms;

namespace AntOptimization.Domain.Interfaces;

public interface IAntColonyOptimizationService
{
    /// <param name="parameters">
    /// When null the implementation uses its own default configuration.
    /// </param>
    (List<int> BestTour, double BestDistance) Optimize(
        double[,] distanceMatrix, int? startCity = null, ACOParameters? parameters = null);

    (List<int> BestTour, double BestDistance, List<IterationSnapshot> History) OptimizeWithHistory(
        double[,] distanceMatrix, int? startCity = null, ACOParameters? parameters = null);
}
