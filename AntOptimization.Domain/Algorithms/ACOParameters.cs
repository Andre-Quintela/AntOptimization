namespace AntOptimization.Domain.Algorithms;

public class ACOParameters
{
    public int NumberOfAnts { get; set; } = 20;
    public double EvaporationRate { get; set; } = 0.5;
    public double Alpha { get; set; } = 1.0;
    public double Beta { get; set; } = 2.0;
    public int Iterations { get; set; } = 100;

    /// <summary>
    /// The literature defaults, kept as the baseline every experiment compares against.
    /// </summary>
    public static ACOParameters Literature => new();

    /// <summary>
    /// Configuration selected over the hyperparameter dataset (<c>datasets/vitoria-es/</c>): out of
    /// the 324 in the grid, the one with the lowest mean gap across all 330 instances (0.566%
    /// against 1.045% for <see cref="Literature"/>, which ranks 139th). Selecting it per training
    /// fold and measuring on held-out instances gives 0.579%, which is the honest estimate — 80.8%
    /// of the margin available to a per-instance oracle. It costs roughly 4.5x the time of
    /// <see cref="Literature"/>, since it uses twice the ants and twice the iterations.
    ///
    /// A per-instance recommender trained on the same dataset did not beat this single
    /// configuration (0.582% vs 0.579%, Wilcoxon p = 0.98), which is why the application ships a
    /// fixed configuration instead of a model. It is only valid up to
    /// <see cref="TunedMaxPoints"/> — see <see cref="ForInstanceSize"/>.
    /// </summary>
    public static ACOParameters Tuned => new()
    {
        Alpha = 0.5,
        Beta = 2.0,
        NumberOfAnts = 40,
        EvaporationRate = 0.3,
        Iterations = 200,
    };

    /// <summary>
    /// Largest instance the tuned configuration was selected on. The dataset covers n = 5..15, and
    /// the comparison experiment shows the tuning does not survive extrapolation.
    /// </summary>
    public const int TunedMaxPoints = 15;

    /// <summary>
    /// Picks the configuration by instance size, which is the only form of per-instance selection
    /// the experiments support.
    ///
    /// <see cref="Tuned"/> wins clearly inside the range it was selected on (gap 0.00% against
    /// 0.03% at n = 10 and 0.75% against 2.22% at n = 15) and loses outside it (5.12% against
    /// 3.33% at n = 30; 11.54% against 2.69% at n = 50): its low alpha weakens pheromone
    /// exploitation, which pays off in the tiny search space of a small instance and stops paying
    /// once the instance grows. The threshold is therefore the edge of the measured range, not a
    /// fitted crossover — the experiment has no sizes between 15 and 30, so where the two curves
    /// actually cross is unknown.
    /// </summary>
    public static ACOParameters ForInstanceSize(int pointCount) =>
        pointCount <= TunedMaxPoints ? Tuned : Literature;
}
