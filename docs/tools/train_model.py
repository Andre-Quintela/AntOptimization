"""Treina e valida o modelo substituto que recomenda hiperparametros do ACO.

Le o runs.csv exportado pelo modulo de geracao de dados, agrega as repeticoes e treina modelos de
regressao do gap (%) em funcao das features da instancia mais os cinco hiperparametros. O modelo e
usado como recomendador: para uma instancia, pontua as 324 configuracoes da grade e escolhe a de
menor gap previsto.

Uso:
    python train_model.py [caminho/para/runs.csv]

Padrao: ../../datasets/vitoria-es/runs.csv
Saida:  ../../datasets/modelo/{aggregated.csv,metrics.json,recommendations.csv}

A agregacao e cara (196 MB de CSV), por isso fica em cache em aggregated.csv; apague o arquivo para
refaze-la.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, "..", "..", "datasets", "vitoria-es", "runs.csv")
OUT_DIR = os.path.join(HERE, "..", "..", "datasets", "modelo")
SEED = 20251109

# Configuracao padrao da aplicacao (AntColonyOptimizationService.DefaultParameters).
DEFAULT_CONFIG = {"alpha": 1.0, "beta": 2.0, "n_ants": 20,
                  "evaporation_rate": 0.5, "iterations": 100}

HYPERPARAMETERS = ["alpha", "beta", "n_ants", "evaporation_rate", "iterations"]

# Tamanhos do conjunto de candidatas testados: o recomendador so pode escolher entre as k melhores
# configuracoes do treino. k=1 reproduz a configuracao global unica e k=324 e a grade inteira.
CANDIDATE_SETS = [1, 3, 5, 10, 20, 50, 324]

# Features da instancia. Todas calculaveis para uma instancia nova SEM conhecer o otimo: e por isso
# que optimal_distance_m, nearest_neighbor_gap_percent e two_opt_gap_percent ficam de fora. Um
# modelo que ve o otimo preve o gap trivialmente e nao serve para nada.
INSTANCE_FEATURES = [
    "point_count", "region_area_km2", "point_density_per_km2",
    "centroid_distance_mean_km", "centroid_distance_std_km",
    "spatial_nearest_neighbor_mean_km", "clark_evans_ratio",
    "cost_mean_km", "cost_std_km", "cost_min_km", "cost_max_km", "cost_median_km",
    "cost_coefficient_of_variation", "cost_nearest_neighbor_mean_km",
    "cost_nearest_neighbor_std_km", "asymmetry_index", "detour_index",
    "nearest_neighbor_distance_m", "two_opt_distance_m",
]

FEATURES = INSTANCE_FEATURES + HYPERPARAMETERS

# Colunas lidas do runs.csv (o arquivo inteiro tem 52; ler so o necessario poupa memoria e tempo).
READ_COLUMNS = INSTANCE_FEATURES + HYPERPARAMETERS + [
    "instance_id", "config_key", "gap_percent", "best_distance_m",
    "optimal_distance_m", "execution_time_ms",
]


def aggregate(path):
    """Media das repeticoes por (instancia, configuracao).

    O ruido da semente nao e previsivel por definicao, entao o alvo e a media das repeticoes; o
    desvio entre elas fica guardado como diagnostico.
    """
    print("lendo", os.path.abspath(path), "...", flush=True)
    runs = pd.read_csv(path, usecols=READ_COLUMNS)
    print(f"  {len(runs):,} execucoes".replace(",", "."), flush=True)

    keys = ["instance_id", "config_key"]
    grouped = runs.groupby(keys, as_index=False, sort=False).agg(
        gap_percent=("gap_percent", "mean"),
        gap_std=("gap_percent", "std"),
        best_distance_m=("best_distance_m", "mean"),
        execution_time_ms=("execution_time_ms", "mean"),
        repetitions=("gap_percent", "size"),
        **{c: (c, "first") for c in INSTANCE_FEATURES + HYPERPARAMETERS +
           ["optimal_distance_m"]},
    )
    # Alvo alternativo: razao sobre o 2-Opt, que normaliza a dificuldade da instancia.
    grouped["ratio_two_opt"] = grouped["best_distance_m"] / grouped["two_opt_distance_m"]
    # Identificador da regiao: as tres escalas espaciais tem areas distintas.
    grouped["region"] = grouped["region_area_km2"].round(1)
    return grouped


def load(path):
    os.makedirs(OUT_DIR, exist_ok=True)
    cache = os.path.join(OUT_DIR, "aggregated.csv")
    if os.path.exists(cache):
        print("usando cache", os.path.abspath(cache), flush=True)
        return pd.read_csv(cache)
    data = aggregate(path)
    data.to_csv(cache, index=False)
    print(f"  agregado para {len(data):,} amostras".replace(",", "."), flush=True)
    return data


def models():
    """Do mais simples ao menos. Um modelo interpretavel e mais defensavel numa banca, e tambem
    mais barato de embutir no Domain, que nao pode ter dependencias externas."""
    return {
        "Media (baseline)": DummyRegressor(strategy="mean"),
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0, random_state=None)),
        "Arvore (prof. 6)": DecisionTreeRegressor(max_depth=6, random_state=SEED),
        "Random Forest": RandomForestRegressor(
            n_estimators=200, min_samples_leaf=5, n_jobs=-1, random_state=SEED),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=300, max_depth=4, learning_rate=0.1, random_state=SEED),
    }


def default_mask(data):
    mask = pd.Series(True, index=data.index)
    for column, value in DEFAULT_CONFIG.items():
        mask &= np.isclose(data[column], value)
    return mask


def recommend(model, test, target):
    """Para cada instancia do teste, a configuracao de menor valor previsto."""
    predicted = model.predict(test[FEATURES])
    frame = test.assign(predicted=predicted)
    best = frame.loc[frame.groupby("instance_id")["predicted"].idxmin()]
    return best.set_index("instance_id")


def recommender_metrics(train, test, model, target):
    """Compara, por instancia de teste, o gap da configuracao padrao, da recomendada, da melhor
    configuracao global e do oraculo. Nenhuma execucao nova de ACO: as 324 configuracoes ja foram
    executadas em todas as instancias, entao o gap real da recomendacao esta no proprio dataset."""
    chosen = recommend(model, test, target)

    # A melhor configuracao global e escolhida SO com o treino, senao vaza o teste.
    global_best_key = train.groupby("config_key")["gap_percent"].mean().idxmin()
    global_rows = test[test["config_key"] == global_best_key].set_index("instance_id")

    default_rows = test[default_mask(test)].set_index("instance_id")
    oracle = test.groupby("instance_id")["gap_percent"].min()

    instances = oracle.index
    out = pd.DataFrame({
        "default_gap": default_rows.loc[instances, "gap_percent"],
        "chosen_gap": chosen.loc[instances, "gap_percent"],
        "global_gap": global_rows.loc[instances, "gap_percent"],
        "oracle_gap": oracle,
        "default_time_ms": default_rows.loc[instances, "execution_time_ms"],
        "chosen_time_ms": chosen.loc[instances, "execution_time_ms"],
        "point_count": default_rows.loc[instances, "point_count"],
        "chosen_config": chosen.loc[instances, "config_key"],
    })
    out["global_config"] = global_best_key
    return out


def margin_recovered(table):
    """Fracao da margem desperdicada pela configuracao padrao que a recomendacao recupera.

    Agregada sobre o conjunto (soma dos numeradores / soma dos denominadores) em vez de media das
    razoes por instancia: nas instancias em que a padrao ja e otima o denominador e zero, e a media
    das razoes seria indefinida ou dominada por casos triviais.
    """
    gained = (table["default_gap"] - table["chosen_gap"]).sum()
    available = (table["default_gap"] - table["oracle_gap"]).sum()
    return gained / available if available > 0 else float("nan")


def evaluate(data, target, splits):
    """Para cada modelo: RMSE/R2 e as metricas de recomendador, agregados sobre os folds."""
    results = {}
    for name, factory in models().items():
        rmse, r2, tables = [], [], []
        for train_idx, test_idx in splits:
            train, test = data.iloc[train_idx], data.iloc[test_idx]
            model = factory
            model.fit(train[FEATURES], train[target])
            predicted = model.predict(test[FEATURES])
            rmse.append(float(np.sqrt(mean_squared_error(test[target], predicted))))
            r2.append(float(r2_score(test[target], predicted)))
            tables.append(recommender_metrics(train, test, model, target))

        table = pd.concat(tables)
        results[name] = {
            "rmse": float(np.mean(rmse)),
            "r2": float(np.mean(r2)),
            "default_gap": float(table["default_gap"].mean()),
            "chosen_gap": float(table["chosen_gap"].mean()),
            "global_gap": float(table["global_gap"].mean()),
            "oracle_gap": float(table["oracle_gap"].mean()),
            "margin_recovered": float(margin_recovered(table)),
            "beats_default_pct": float((table["chosen_gap"] < table["default_gap"] - 1e-9).mean() * 100),
            "beats_global_pct": float((table["chosen_gap"] < table["global_gap"] - 1e-9).mean() * 100),
            "default_time_ms": float(table["default_time_ms"].mean()),
            "chosen_time_ms": float(table["chosen_time_ms"].mean()),
            "distinct_configs": int(table["chosen_config"].nunique()),
        }
        results[name]["_table"] = table
        print(f"  {name:<20} RMSE {results[name]['rmse']:6.3f}  R2 {results[name]['r2']:7.3f}"
              f"  gap rec. {results[name]['chosen_gap']:6.3f}%"
              f"  margem {results[name]['margin_recovered'] * 100:6.1f}%", flush=True)
    return results


def group_kfold_splits(data, folds=5):
    splitter = GroupKFold(n_splits=folds)
    return list(splitter.split(data, groups=data["instance_id"]))


def leave_one_region_out_splits(data):
    splits = []
    for region in sorted(data["region"].unique()):
        test = np.flatnonzero((data["region"] == region).to_numpy())
        train = np.flatnonzero((data["region"] != region).to_numpy())
        splits.append((train, test))
    return splits


def forest():
    return RandomForestRegressor(n_estimators=200, min_samples_leaf=5,
                                 n_jobs=-1, random_state=SEED)


def pick_from(test, predicted, ranking, k, defaults, oracle):
    """Melhor configuracao prevista entre as k melhores do treino, por instancia."""
    allowed = test["config_key"].isin(set(ranking.index[:k]))
    pool = test[allowed].assign(predicted=predicted[allowed])
    chosen = pool.loc[pool.groupby("instance_id")["predicted"].idxmin()].set_index("instance_id")
    instances = oracle.index
    return pd.DataFrame({
        "default_gap": defaults.loc[instances, "gap_percent"],
        "chosen_gap": chosen.loc[instances, "gap_percent"],
        "oracle_gap": oracle,
        "point_count": defaults.loc[instances, "point_count"],
        "time_ms": chosen.loc[instances, "execution_time_ms"],
        "config_key": chosen.loc[instances, "config_key"],
    })


def fold_context(train, test):
    """Peças que todo fold precisa: modelo, previsoes, ranking do treino, padrao e oraculo."""
    model = forest().fit(train[FEATURES], train["gap_percent"])
    predicted = pd.Series(model.predict(test[FEATURES]), index=test.index)
    ranking = train.groupby("config_key")["gap_percent"].mean().sort_values()
    defaults = test[default_mask(test)].set_index("instance_id")
    oracle = test.groupby("instance_id")["gap_percent"].min()
    return predicted, ranking, defaults, oracle


def within_instance_spearman(data, splits):
    """Correlacao de ordenacao dentro de cada instancia, no conjunto de teste.

    Separa "nao ha sinal aprendivel" de "o modelo erra o minimo": um Spearman alto com margem baixa
    significa que o modelo ordena bem, mas o sinal util e o componente geral, nao o por instancia.
    Instancias em que todas as configuracoes empatam sao excluidas: nelas a ordenacao e indefinida.
    """
    values = []
    for train_idx, test_idx in splits:
        train, test = data.iloc[train_idx], data.iloc[test_idx]
        predicted, _, _, _ = fold_context(train, test)
        frame = test.assign(predicted=predicted)
        for _, group in frame.groupby("instance_id"):
            if group["gap_percent"].nunique() > 1:
                values.append(spearmanr(group["predicted"], group["gap_percent"]).statistic)
    return {"mean": float(np.nanmean(values)), "instances_with_variation": len(values)}


def candidate_sweep(data, splits):
    """Margem recuperada para cada tamanho do conjunto de candidatas.

    ATENCAO: esta varredura olha o teste, entao serve para descrever a curva, nao para escolher k.
    A escolha honesta esta em nested_candidate_selection.
    """
    tables = {k: [] for k in CANDIDATE_SETS}
    for train_idx, test_idx in splits:
        train, test = data.iloc[train_idx], data.iloc[test_idx]
        predicted, ranking, defaults, oracle = fold_context(train, test)
        for k in CANDIDATE_SETS:
            tables[k].append(pick_from(test, predicted, ranking, k, defaults, oracle))

    out = {}
    for k in CANDIDATE_SETS:
        table = pd.concat(tables[k])
        out[k] = {"gap": float(table["chosen_gap"].mean()),
                  "margin_recovered": float(margin_recovered(table)),
                  "time_ms": float(table["time_ms"].mean())}
    return out


def nested_candidate_selection(data, splits):
    """k escolhido numa divisao interna do treino; o teste nunca participa da escolha.

    Sem isso, o k vencedor da varredura e apenas o que calhou de ir melhor no teste.
    """
    outer, globals_, chosen_ks = [], [], []
    for train_idx, test_idx in splits:
        train, test = data.iloc[train_idx].copy(), data.iloc[test_idx]

        scores = {k: [] for k in CANDIDATE_SETS}
        for inner_train, inner_test in GroupKFold(n_splits=4).split(
                train, groups=train["instance_id"]):
            itrain, itest = train.iloc[inner_train], train.iloc[inner_test]
            predicted, ranking, defaults, oracle = fold_context(itrain, itest)
            for k in CANDIDATE_SETS:
                scores[k].append(pick_from(itest, predicted, ranking, k, defaults, oracle))
        k = max(CANDIDATE_SETS, key=lambda key: margin_recovered(pd.concat(scores[key])))
        chosen_ks.append(k)

        # Um unico ajuste por fold externo serve para as duas politicas: a do modelo (k escolhido
        # internamente) e a da configuracao global (k = 1), que e o concorrente a bater.
        predicted, ranking, defaults, oracle = fold_context(train, test)
        outer.append(pick_from(test, predicted, ranking, k, defaults, oracle))
        globals_.append(pick_from(test, predicted, ranking, 1, defaults, oracle))

    model_table, global_table = pd.concat(outer), pd.concat(globals_)
    difference = global_table["chosen_gap"] - model_table["chosen_gap"]
    non_zero = difference[np.abs(difference) > 1e-9]
    return {
        "chosen_k_per_fold": chosen_ks,
        "model_gap": float(model_table["chosen_gap"].mean()),
        "model_margin_recovered": float(margin_recovered(model_table)),
        "model_time_ms": float(model_table["time_ms"].mean()),
        "global_gap": float(global_table["chosen_gap"].mean()),
        "global_margin_recovered": float(margin_recovered(global_table)),
        "global_time_ms": float(global_table["time_ms"].mean()),
        "global_config": str(global_table["config_key"].mode().iat[0]),
        "instances_model_better": int((difference > 1e-9).sum()),
        "instances_model_worse": int((difference < -1e-9).sum()),
        "instances_tied": int(len(difference) - len(non_zero)),
        "mean_difference_pp": float(difference.mean()),
        "wilcoxon_p": float(wilcoxon(non_zero).pvalue) if len(non_zero) else float("nan"),
        "_model_table": model_table,
        "_global_table": global_table,
    }


def per_size_breakdown(model_table, global_table):
    """Gap por tamanho de instancia: e onde se ve que n <= 7 nao tem margem alguma."""
    frame = pd.DataFrame({
        "point_count": model_table["point_count"],
        "default_gap": model_table["default_gap"],
        "model_gap": model_table["chosen_gap"],
        "global_gap": global_table["chosen_gap"],
        "oracle_gap": model_table["oracle_gap"],
    })
    rows = []
    for point_count, group in frame.groupby("point_count"):
        available = (group["default_gap"] - group["oracle_gap"]).sum()
        rows.append({
            "point_count": int(point_count),
            "instances": len(group),
            "default_gap": group["default_gap"].mean(),
            "model_gap": group["model_gap"].mean(),
            "global_gap": group["global_gap"].mean(),
            "oracle_gap": group["oracle_gap"].mean(),
            "model_margin": (group["default_gap"] - group["model_gap"]).sum() / available * 100
            if available > 0 else float("nan"),
            "global_margin": (group["default_gap"] - group["global_gap"]).sum() / available * 100
            if available > 0 else float("nan"),
        })
    return pd.DataFrame(rows)


def strip_tables(results):
    return {name: {k: v for k, v in metrics.items() if not k.startswith("_")}
            for name, metrics in results.items()}


def main():
    if not os.path.exists(RUNS):
        print("aviso: runs.csv nao encontrado em", os.path.abspath(RUNS),
              "- o modelo nao foi treinado")
        return

    data = load(RUNS)
    print(f"{len(data):,} amostras".replace(",", "."),
          f"| {data['instance_id'].nunique()} instancias",
          f"| {data['config_key'].nunique()} configuracoes",
          f"| {len(data['region'].unique())} regioes", flush=True)

    schemes = {
        "GroupKFold por instancia (5 folds)": group_kfold_splits(data),
        "Hold-out por regiao (3 rotacoes)": leave_one_region_out_splits(data),
    }

    report = {"seed": SEED, "samples": int(len(data)),
              "instances": int(data["instance_id"].nunique()),
              "configurations": int(data["config_key"].nunique()),
              "features": FEATURES, "default_config": DEFAULT_CONFIG,
              "schemes": {}}

    best_table = None
    for scheme, splits in schemes.items():
        print("\n==", scheme, flush=True)
        results = evaluate(data, "gap_percent", splits)
        report["schemes"][scheme] = strip_tables(results)
        if best_table is None:
            winner = min(results, key=lambda n: results[n]["chosen_gap"])
            best_table = (winner, results[winner]["_table"])

    kfold = schemes["GroupKFold por instancia (5 folds)"]

    print("\n== Ha sinal por instancia?", flush=True)
    spearman = within_instance_spearman(data, kfold)
    report["within_instance_spearman"] = spearman
    print(f"  Spearman medio dentro da instancia: {spearman['mean']:+.3f}"
          f"  ({spearman['instances_with_variation']} instancias com variacao)", flush=True)

    print("\n== Restringir as candidatas as k melhores do treino", flush=True)
    print("  (descritivo: esta varredura olha o teste e NAO serve para escolher k)", flush=True)
    sweep = candidate_sweep(data, kfold)
    report["candidate_sweep"] = {str(k): v for k, v in sweep.items()}
    for k, v in sweep.items():
        print(f"  k={k:<4} gap {v['gap']:.3f}%  margem {v['margin_recovered'] * 100:6.1f}%"
              f"  tempo {v['time_ms']:5.1f}ms", flush=True)

    print("\n== k escolhido no treino (validacao aninhada)", flush=True)
    nested = nested_candidate_selection(data, kfold)
    sizes = per_size_breakdown(nested.pop("_model_table"), nested.pop("_global_table"))
    report["nested_selection"] = nested
    print(f"  config global unica  gap {nested['global_gap']:.3f}%"
          f"  margem {nested['global_margin_recovered'] * 100:.1f}%"
          f"  tempo {nested['global_time_ms']:.1f}ms  ({nested['global_config']})", flush=True)
    print(f"  modelo, k={nested['chosen_k_per_fold']}  gap {nested['model_gap']:.3f}%"
          f"  margem {nested['model_margin_recovered'] * 100:.1f}%"
          f"  tempo {nested['model_time_ms']:.1f}ms", flush=True)
    print(f"  modelo melhor em {nested['instances_model_better']}, pior em"
          f" {nested['instances_model_worse']}, igual em {nested['instances_tied']}"
          f" | diferenca media {nested['mean_difference_pp']:+.4f} p.p."
          f" | Wilcoxon p = {nested['wilcoxon_p']:.4f}", flush=True)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)

    sizes.to_csv(os.path.join(OUT_DIR, "per_size.csv"), index=False)
    print("\n== Por tamanho de instancia", flush=True)
    print(sizes.round(3).to_string(index=False), flush=True)

    winner, table = best_table
    table.to_csv(os.path.join(OUT_DIR, "recommendations.csv"))
    print(f"\nmelhor no GroupKFold: {winner}")
    print("ok", os.path.abspath(OUT_DIR))


if __name__ == "__main__":
    main()
