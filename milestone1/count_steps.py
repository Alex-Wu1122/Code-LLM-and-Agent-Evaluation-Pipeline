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


import numpy as np
import json
import matplotlib.pyplot as plt
import os

milestone1_path = os.path.dirname(os.path.abspath(__file__))
nos_json = milestone1_path + "/" + "number_of_steps.json"
nos_jpeg = milestone1_path + "/" + "number_of_steps.jpeg"
def count_steps(model_name: str, instance_id: str) -> int:
    tra_path = os.path.dirname(milestone1_path) +"/" + "Trajectories"
    path= tra_path +"/"+ model_name +"/" + instance_id + "/" + f"{instance_id}.traj"

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    steps = len(data["trajectory"])

    return steps


def write_to_json():
    JSON = {}
    all_instances = solved_instances + unsolved_instances
    for model, instance in all_instances:
        if model not in JSON:
            JSON[model] = {}
        JSON[model][instance] = count_steps(model, instance)
    with open(nos_json, "w", encoding="utf-8") as f:
        json.dump(JSON, f, indent=2)
    print(f"Json save to {nos_json}")

def plot_violin():
    with open(nos_json, "r") as f:
        data = json.load(f)
    solved_data = []
    for model, instance_id in solved_instances:
        item = data[model][instance_id]
        solved_data.append(item)
    unsolved_data = []
    for model, instance_id in unsolved_instances:
        item = data[model][instance_id]
        unsolved_data.append(item)


    fig, ax = plt.subplots(figsize=(10, 10))
    graph = ax.violinplot([solved_data, unsolved_data])
    for body in graph['bodies']:
        body.set_facecolor('#09ed42')  
        body.set_edgecolor('black')
        body.set_alpha(1)

    m_solved = np.mean(solved_data)
    ax.hlines(m_solved, 0.7, 1.3, color='black')
    ax.text(1, m_solved, f'{m_solved:.1f}', ha='center', weight='bold')
    m_unsolved = np.mean(unsolved_data)
    ax.hlines(m_unsolved, 1.7, 2.3, color='black', lw=1.5)
    ax.text(2, m_unsolved, f'{m_unsolved:.1f}', ha='center', weight='bold')

    ax.set_xticks([1, 2])
    ax.set_xticklabels(["Success", "Failure"])
    ax.set_ylabel("Iterations")
    ax.yaxis.grid(True, linestyle='--')
    plt.savefig(nos_jpeg)
    plt.close()
    print(f"Jpeg save to {nos_jpeg}")

if __name__ == "__main__":
    write_to_json()
    plot_violin()