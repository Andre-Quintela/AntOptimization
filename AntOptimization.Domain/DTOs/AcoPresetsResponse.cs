using AntOptimization.Domain.Algorithms;

namespace AntOptimization.Domain.DTOs;

/// <summary>
/// The parameter sets the interface offers. "Tuned" is the outcome of the hyperparameter experiment
/// (see <see cref="ACOParameters.Tuned"/>) and is what the application uses when the request does
/// not say otherwise; "literature" is kept so the two can be compared from the interface.
/// </summary>
public class AcoPresetsResponse
{
    public string DefaultPreset { get; set; } = "tuned";
    public List<AcoPresetDto> Presets { get; set; } = [];

    public static AcoPresetsResponse Build() => new()
    {
        Presets =
        [
            new AcoPresetDto
            {
                Name = "tuned",
                Label = "Ajustada",
                Description = "Configuração de menor gap médio entre as 324 avaliadas sobre as 330 "
                              + "instâncias do conjunto de dados, válida até 15 pontos. Reduz o gap "
                              + "médio de 1,045% para 0,579%, ao custo de cerca de 4,5 vezes o "
                              + "tempo de execução. Acima de 15 pontos ela perde para a padrão.",
                Parameters = AcoParametersDto.From(ACOParameters.Tuned),
            },
            new AcoPresetDto
            {
                Name = "literature",
                Label = "Padrão da literatura",
                Description = "Valores usuais na literatura de Otimização por Colônia de Formigas, "
                              + "mantidos como referência de comparação.",
                Parameters = AcoParametersDto.From(ACOParameters.Literature),
            },
        ],
    };
}

public class AcoPresetDto
{
    public string Name { get; set; } = string.Empty;
    public string Label { get; set; } = string.Empty;
    public string Description { get; set; } = string.Empty;
    public AcoParametersDto Parameters { get; set; } = new();
}
