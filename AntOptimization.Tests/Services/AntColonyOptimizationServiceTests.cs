using AntOptimization.Domain.Algorithms;
using AntOptimization.Services;
using FluentAssertions;
using Xunit;

namespace AntOptimization.Tests.Services;

public class AntColonyOptimizationServiceTests
{
    private static double[,] ThreeCityMatrix => new double[,]
    {
        {  0, 50, 80 },
        { 50,  0, 60 },
        { 80, 60,  0 }
    };

    [Fact]
    public void Optimize_ReturnsValidTour_VisitsAllCities()
    {
        var service = new AntColonyOptimizationService();

        var (bestTour, _) = service.Optimize(ThreeCityMatrix);

        bestTour.Should().HaveCount(3);
        bestTour.Should().OnlyHaveUniqueItems();
        bestTour.Should().BeEquivalentTo(new[] { 0, 1, 2 });
    }

    [Fact]
    public void Optimize_WithFixedStart_TourBeginsAtCorrectCity()
    {
        var service = new AntColonyOptimizationService();

        var (bestTour, _) = service.Optimize(ThreeCityMatrix, startCity: 1);

        bestTour[0].Should().Be(1);
    }

    [Fact]
    public void Optimize_ReturnsPositiveDistance()
    {
        var service = new AntColonyOptimizationService();

        var (_, bestDistance) = service.Optimize(ThreeCityMatrix);

        bestDistance.Should().BePositive();
    }

    [Fact]
    public void OptimizeWithHistory_UsesTunedParametersByDefault()
    {
        var service = new AntColonyOptimizationService();

        var (_, _, history) = service.OptimizeWithHistory(ThreeCityMatrix);

        // The service ships the configuration selected by the hyperparameter experiment, not the
        // literature defaults; one snapshot per iteration.
        history.Should().HaveCount(ACOParameters.Tuned.Iterations);
        ACOParameters.Tuned.Iterations.Should().NotBe(ACOParameters.Literature.Iterations);
    }

    [Fact]
    public void OptimizeWithHistory_FallsBackToLiteratureOnLargeInstances()
    {
        var service = new AntColonyOptimizationService();
        int n = ACOParameters.TunedMaxPoints + 1;
        var matrix = new double[n, n];
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                matrix[i, j] = i == j ? 0 : 10 + (i + j) % 7;

        var (_, _, history) = service.OptimizeWithHistory(matrix);

        history.Should().HaveCount(ACOParameters.Literature.Iterations);
    }

    [Fact]
    public void OptimizeWithHistory_HonoursExplicitParameters()
    {
        var service = new AntColonyOptimizationService();
        var parameters = new ACOParameters { Iterations = 7, NumberOfAnts = 3 };

        var (_, _, history) = service.OptimizeWithHistory(ThreeCityMatrix, parameters: parameters);

        history.Should().HaveCount(7);
        history[0].AntTours.Should().HaveCount(3);
    }

    [Fact]
    public void Optimize_HonoursExplicitParameters()
    {
        var service = new AntColonyOptimizationService();

        var (bestTour, bestDistance) = service.Optimize(
            ThreeCityMatrix, startCity: 2, parameters: new ACOParameters { Iterations = 5 });

        bestTour[0].Should().Be(2);
        bestDistance.Should().BePositive();
    }

    [Fact]
    public void OptimizeWithHistory_ReturnsValidBestTour()
    {
        var service = new AntColonyOptimizationService();

        var (bestTour, _, _) = service.OptimizeWithHistory(ThreeCityMatrix);

        bestTour.Should().HaveCount(3);
        bestTour.Should().OnlyHaveUniqueItems();
    }
}
