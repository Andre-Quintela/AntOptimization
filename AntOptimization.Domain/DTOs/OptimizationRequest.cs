namespace AntOptimization.Domain.DTOs;

public class OptimizationRequest
{
    public List<LocationDto> Locations { get; set; } = [];
    public int? StartLocationIndex { get; set; }

    /// <summary>
    /// Optional override of the ACO parameters. When null the service uses its default, which is
    /// the configuration selected by the hyperparameter experiment.
    /// </summary>
    public AcoParametersDto? AcoParameters { get; set; }
}
