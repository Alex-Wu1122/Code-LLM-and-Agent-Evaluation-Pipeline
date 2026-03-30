import pandas as pd
import os
import json
import csv

solved_instances = [
    ("deepseek-v3", "django__django-13933"),
    ("deepseek-v3", "matplotlib__matplotlib-26113"),
    ("deepseek-v3", "sphinx-doc__sphinx-7889"),
    ("gpt-5-mini", "django__django-11333"),
    ("gpt-5-mini", "django__django-15731"),
]

unsolved_instances = [
    ("deepseek-v3", "astropy__astropy-8707"),
    ("deepseek-v3", "django__django-11999"),
    ("deepseek-v3", "django__django-12774"),
    ("deepseek-v3", "django__django-12965"),
    ("deepseek-v3", "django__django-13033"),
    ("deepseek-v3", "django__django-13512"),
    ("deepseek-v3", "django__django-14787"),
    ("deepseek-v3", "pydata__xarray-7229"),
    ("deepseek-v3", "pytest-dev__pytest-7324"),
    ("gpt-5-mini", "django__django-13089"),
    ("gpt-5-mini", "matplotlib__matplotlib-20488"),
    ("gpt-5-mini", "pydata__xarray-4695"),
    ("gpt-5-mini", "sphinx-doc__sphinx-9258"),
    ("gpt-5-mini", "sympy__sympy-18698"),
    ("gpt-5-mini", "sympy__sympy-23413"),
]

csv_file_path = 'trajectory_metrics.csv'
milestone3_path = os.path.dirname(os.path.abspath(__file__))

def collect_graph_metrics(model_name: str, instance_id: str) -> dict:
    graph_files = os.listdir('graphs') # files from task 1
    result = {}

    data = []
    with open(csv_file_path, mode='r', encoding='utf-8') as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            data.append(row)

    if model_name == 'deepseek-v3':
        model_name_path = 'deepseek_v3'
    elif model_name == 'gpt-5-mini':
        model_name_path = 'gpt5_mini'
    else:
        assert(False)

    for row in data:
        instance = row['instance']
        if instance != instance_id or f'{model_name_path}-{instance}.json' not in graph_files:
            continue
        result['NodeCount'] = float(row['node_count'])
        result['TempEdgeCount'] = float(row['exec_edge_count'])
        result['LoopCount'] = float(row['loop_count'])
        result['AvgLoopLength'] = float(row['avg_loop_length'])
        result['StructuralEdgeCount'] = float(row['hier_edge_count'])
        result['StructuralBreadth'] = float(row['max_view_span'])
        break

    return result

def write_graph_metrics_to_json():
    out_path = milestone3_path + "/" + "graph_metrics.json"
    result_solved = { "gpt-5-mini": {}, "deepseek-v3": {} }
    result_unsolved = { "gpt-5-mini": {}, "deepseek-v3": {} }

    metric_keys = ['NodeCount', 'TempEdgeCount','LoopCount','AvgLoopLength','StructuralEdgeCount','StructuralBreadth']
    metrics_solved = {k : 0.0 for k in metric_keys}
    metrics_unsolved = {k : 0.0 for k in metric_keys}

    for model, instance_id in solved_instances:
        metrics = result_solved[model][instance_id] = collect_graph_metrics(model, instance_id)
        for k in metric_keys:
            metrics_solved[k] += float(metrics[k]) / len(solved_instances)
    
    print(metrics_solved)

    for model, instance_id in unsolved_instances:
        metrics = result_unsolved[model][instance_id] = collect_graph_metrics(model, instance_id)
        for k in metric_keys:
            metrics_unsolved[k] += float(metrics[k]) / len(unsolved_instances)

    print(metrics_unsolved)

    result = {}
    result['gpt-5-mini'] = result_solved['gpt-5-mini'] | result_unsolved['gpt-5-mini']
    result['deepseek-v3'] = result_solved['deepseek-v3'] | result_unsolved['deepseek-v3']
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(f"output: {out_path}")


def _to_bool(x) -> bool:
    return str(x).strip().lower() == "true"


def detect_inefficiency_patterns(model_name: str, instance_id: str) -> dict:
    patterns = [
        "repeat_failed_edit",
        "flip_flop",
        "scroll_behavior",
        "back_and_forth_switch",
        "zoom_out",
        "abandonment",
    ]

    with open(csv_file_path, mode='r', encoding='utf-8') as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            if row["instance"] != instance_id:
                continue

            resolution = row["resolution"].strip().lower()
            if resolution not in {"resolved", "unresolved"}:
                raise ValueError(f"Unexpected resolution value: {resolution}")

            detected = [p for p in patterns if _to_bool(row[p])]

            return {
                "Status": resolution,
                "Patterns": detected,
            }

    raise ValueError(f"Instance not found in CSV: {instance_id}")

def write_inefficiency_patterns_to_json():
    out_path = os.path.join(milestone3_path, "inefficiency_patterns.json")
    result = {"gpt-5-mini": {}, "deepseek-v3": {}}

    all_instances = solved_instances + unsolved_instances
    for model, instance_id in all_instances:
        result[model][instance_id] = detect_inefficiency_patterns(model, instance_id)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(f"output: {out_path}")

if __name__ == '__main__':
    write_graph_metrics_to_json()
    write_inefficiency_patterns_to_json()