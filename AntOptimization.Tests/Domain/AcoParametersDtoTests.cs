using AntOptimization.Domain.Algorithms;
using AntOptimization.Domain.DTOs;
using FluentAssertions;
using Xunit;

namespace AntOptimization.Tests.Domain;

public class AcoParametersDtoTests
{
    [Fact]
    public void Validate_AcceptsDefaults()
    {
        new AcoParametersDto().Validate().Should().BeNull();
    }

    [Theory]
    [InlineData(-0.1, 2.0, 20, 0.5, 100)]   // alpha negativo inverteria o sinal do feromônio
    [InlineData(1.0, -1.0, 20, 0.5, 100)]   // beta negativo inverteria a heurística
    [InlineData(1.0, 2.0, 20, -0.1, 100)]   // evaporação fora de [0, 1]
    [InlineData(1.0, 2.0, 20, 1.5, 100)]
    [InlineData(1.0, 2.0, 0, 0.5, 100)]     // sem formigas não há construção de rota
    [InlineData(1.0, 2.0, 201, 0.5, 100)]   // acima do teto que protege o servidor
    [InlineData(1.0, 2.0, 20, 0.5, 0)]
    [InlineData(1.0, 2.0, 20, 0.5, 2001)]
    public void Validate_RejectsOutOfRange(
        double alpha, double beta, int ants, double evaporation, int iterations)
    {
        var dto = new AcoParametersDto
        {
            Alpha = alpha,
            Beta = beta,
            NumberOfAnts = ants,
            EvaporationRate = evaporation,
            Iterations = iterations,
        };

        dto.Validate().Should().NotBeNull();
    }

    [Fact]
    public void Validate_AcceptsBoundaries()
    {
        new AcoParametersDto { Alpha = 0, Beta = 0, NumberOfAnts = 1, EvaporationRate = 0, Iterations = 1 }
            .Validate().Should().BeNull();
        new AcoParametersDto { NumberOfAnts = 200, EvaporationRate = 1, Iterations = 2000 }
            .Validate().Should().BeNull();
    }

    [Fact]
    public void RoundTrip_PreservesEveryParameter()
    {
        var original = ACOParameters.Tuned;

        var result = AcoParametersDto.From(original).ToParameters();

        result.Should().BeEquivalentTo(original);
    }

    [Fact]
    public void Presets_ExposeTunedAsDefaultAndKeepLiteratureForComparison()
    {
        var response = AcoPresetsResponse.Build();

        response.DefaultPreset.Should().Be("tuned");
        response.Presets.Should().HaveCount(2);

        var tuned = response.Presets.Single(p => p.Name == "tuned");
        tuned.Parameters.Should().BeEquivalentTo(AcoParametersDto.From(ACOParameters.Tuned));

        var literature = response.Presets.Single(p => p.Name == "literature");
        literature.Parameters.Should().BeEquivalentTo(AcoParametersDto.From(ACOParameters.Literature));

        response.Presets.Should().AllSatisfy(p =>
        {
            p.Label.Should().NotBeNullOrWhiteSpace();
            p.Description.Should().NotBeNullOrWhiteSpace();
            p.Parameters.Validate().Should().BeNull();
        });
    }

    [Fact]
    public void TunedConfiguration_IsTheOneSelectedByTheExperiment()
    {
        // Guarda o resultado do experimento: se alguém mudar estes valores, a Tabela 1 e a seção de
        // resultados do artigo deixam de corresponder ao que a aplicação executa.
        var tuned = ACOParameters.Tuned;

        tuned.Alpha.Should().Be(0.5);
        tuned.Beta.Should().Be(2.0);
        tuned.NumberOfAnts.Should().Be(40);
        tuned.EvaporationRate.Should().Be(0.3);
        tuned.Iterations.Should().Be(200);
    }

    [Theory]
    [InlineData(2)]
    [InlineData(15)]
    public void ForInstanceSize_UsesTunedInsideTheMeasuredRange(int pointCount)
    {
        ACOParameters.ForInstanceSize(pointCount)
            .Should().BeEquivalentTo(ACOParameters.Tuned);
    }

    [Theory]
    [InlineData(16)]
    [InlineData(30)]
    [InlineData(50)]
    public void ForInstanceSize_FallsBackToLiteratureOutsideIt(int pointCount)
    {
        // A configuração ajustada chega a 11,54% de gap em 50 pontos contra 2,69% da padrão, então
        // extrapolá-la pioraria a aplicação justamente nas instâncias maiores.
        ACOParameters.ForInstanceSize(pointCount)
            .Should().BeEquivalentTo(ACOParameters.Literature);
    }
}
