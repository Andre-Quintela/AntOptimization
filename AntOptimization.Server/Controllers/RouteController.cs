using System.Text.Json;
using AntOptimization.Domain.DTOs;
using AntOptimization.Domain.Interfaces;
using Microsoft.AspNetCore.Http.Features;
using Microsoft.AspNetCore.Mvc;

namespace AntOptimization.Server.Controllers;

[ApiController]
[Route("api/routes")]
public class RouteController : ControllerBase
{
    private readonly IRouteService _routeService;
    private readonly ICompareRouteService _compareRouteService;

    public RouteController(IRouteService routeService, ICompareRouteService compareRouteService)
    {
        _routeService = routeService;
        _compareRouteService = compareRouteService;
    }

    /// <summary>
    /// Parameter sets offered by the interface. The tuned one is the result of the hyperparameter
    /// experiment and is what the server uses when a request does not send parameters.
    /// </summary>
    [HttpGet("aco-presets")]
    public ActionResult<AcoPresetsResponse> AcoPresets() => Ok(AcoPresetsResponse.Build());

    [HttpPost("optimize")]
    public async Task<ActionResult<OptimizationResponse>> Optimize([FromBody] OptimizationRequest request)
    {
        if (request.Locations.Count < 2)
            return BadRequest("At least 2 locations are required.");

        if (request.AcoParameters?.Validate() is { } parameterError)
            return BadRequest(parameterError);

        if (request.StartLocationIndex.HasValue &&
            (request.StartLocationIndex.Value < 0 || request.StartLocationIndex.Value >= request.Locations.Count))
            return BadRequest("StartLocationIndex is out of range.");

        var result = await _routeService.OptimizeRouteAsync(request);
        return Ok(result);
    }

    [HttpPost("compare")]
    public async Task<ActionResult<CompareOptimizationResponse>> Compare([FromBody] CompareOptimizationRequest request)
    {
        if (request.Locations.Count < 2)
            return BadRequest("At least 2 locations are required.");

        if (request.StartLocationIndex.HasValue &&
            (request.StartLocationIndex.Value < 0 || request.StartLocationIndex.Value >= request.Locations.Count))
            return BadRequest("StartLocationIndex is out of range.");

        var result = await _compareRouteService.CompareRoutesAsync(request);
        return Ok(result);
    }

    [HttpPost("optimize-visual")]
    public async Task OptimizeVisual([FromBody] OptimizationRequest request)
    {
        if (request.Locations.Count < 2)
        {
            Response.StatusCode = 400;
            await Response.WriteAsync("At least 2 locations are required.");
            return;
        }

        if (request.StartLocationIndex.HasValue &&
            (request.StartLocationIndex.Value < 0 || request.StartLocationIndex.Value >= request.Locations.Count))
        {
            Response.StatusCode = 400;
            await Response.WriteAsync("StartLocationIndex is out of range.");
            return;
        }

        if (request.AcoParameters?.Validate() is { } parameterError)
        {
            Response.StatusCode = 400;
            await Response.WriteAsync(parameterError);
            return;
        }

        Response.ContentType = "text/event-stream";
        Response.Headers.Append("Cache-Control", "no-cache");

        HttpContext.Features.Get<IHttpResponseBodyFeature>()?.DisableBuffering();

        var jsonOptions = new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase };

        try
        {
            await foreach (var eventData in _routeService.OptimizeRouteVisualAsync(request, HttpContext.RequestAborted))
            {
                var json = JsonSerializer.Serialize(eventData, eventData.GetType(), jsonOptions);
                await Response.WriteAsync($"data: {json}\n\n", HttpContext.RequestAborted);
                await Response.Body.FlushAsync(HttpContext.RequestAborted);
            }
        }
        catch (OperationCanceledException)
        {
            // Client disconnected
        }
    }
}
