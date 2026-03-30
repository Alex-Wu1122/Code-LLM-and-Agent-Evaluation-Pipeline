import json
import os
import re
import numpy as np
import matplotlib.pyplot as plt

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

milestone2_path = os.path.dirname(os.path.abspath(__file__))
tra_path = os.path.dirname(milestone2_path) + "/" + "Trajectories"


def count_tool_use(model_name: str, instance_id: str) -> dict: # This cannot be changed
    TOOLS = ["view", "create", "str_replace", "insert", "undo_edit"]
    counts = {tool:0 for tool in TOOLS}
    traj_file = os.path.join(tra_path, model_name, f"{instance_id}.traj")

    with open(traj_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    trajectory = data.get("trajectory", [])
    for i, step in enumerate(trajectory, start=1):
        action = step.get("action", "")
        if not action:
            continue
        parts = action.split()
        if len(parts) < 2:
            continue
        
        if parts[0] == "str_replace_editor" and parts[1] in TOOLS:
            counts[parts[1]] += 1

    return counts

def dump_count_tool_use_json():
    result = {
        "gpt-5-mini": {},
        "deepseek-v3": {}
    }
    all_instances = solved_instances + unsolved_instances
    for model, instance_id in all_instances:
        result[model][instance_id] = count_tool_use(model, instance_id)

    out_path = milestone2_path + "/" + "count_tool_use.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"answer dumped to {out_path}")


def is_navigation(action: str) -> bool:

    Navigation_Command = {"find_file", "grep", "wc", "search_dir", "ls","cat", "awk", "sed", "tail", "search_file","find", "head"}

    Not_Navigation_Command = {"git", "applypatch", "rm", "pip3", "touch","echo", "cp", "pytest", "submit", "mv", "pip", "mkdir", "python3", "python"}

    tokens = action.split()
    if not tokens:
        return False

    if tokens[0] == "str_replace_editor" and tokens[1] == "view" and len(tokens) >= 2:
        return True
    # taking the command after bash -lc
    if action.startswith("bash -lc "):
        true_command = action[len("bash -lc "):].lstrip("\"'").lstrip()
        tokens = true_command.split()
    if not tokens:
        return False
    if tokens[0] in Not_Navigation_Command:
        return False
    if tokens[0] in Navigation_Command:
        if tokens[0] == "cat" and ("cat >" in action or "cat <<" in action):
            return False
        return True

    return False

def locate_navigation(model_name: str, instance_id: str) -> list[int]: # This cannot be changed

    path = tra_path + "/" + model_name + "/" + f"{instance_id}.traj"
    with open(path, "r", encoding="utf-8") as f:
        steps = json.load(f)["trajectory"]
    nav_steps = []
    for idx, step in enumerate(steps, start=1):
        action = step.get("action") or ""
        if is_navigation(action):
            nav_steps.append(idx)
    return nav_steps

def write_locate_navigation_json():
    result = {}
    all_instances = solved_instances + unsolved_instances
    for model, instance_id in all_instances:
        if model not in result:
            result[model] = {}
        result[model][instance_id] = locate_navigation(model, instance_id)
    out_path = milestone2_path + "/" + "locate_navigation.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"answer dumped to {out_path}")

def locate_generated_tests(model_name: str, instance_id: str) -> dict: # This cannot be changed
    path = "/".join([tra_path, model_name, f"{instance_id}.traj"])
    with open(path, "r", encoding="utf-8") as json_file:
        traj = json.load(json_file)["trajectory"]

    # verb + noun, what the agent says it is trying to do
    THOUGHT_PATTERNS = [
        # create/write/generate
        re.compile(
            r"\b(create|write|add|generate|build|prepare|craft|develop)\b.{0,140}\b"
            r"(test( script| file| case| suite)?|unit test|regression test)\b",
            re.IGNORECASE,
        ),
        # run/execute
        re.compile(
            r"\b(run|execute|rerun)\b.{0,120}\b"
            r"(test|pytest|manage\.py\s+test|runtests|test script)\b",
            re.IGNORECASE,
        ),
        # verify/confirm/validate/check 
        re.compile(
            r"\b(verify|confirm|validate|check)\b.{0,120}\b(test|script)\b",
            re.IGNORECASE,
        ),
        # test/script ... pass/fail/confirm/demonstrates
        re.compile(
            r"\b(test|script)\b.{0,140}\b"
            r"(pass|passed|failing|failed|confirm|confirms|demonstrates|output|result)\b",
            re.IGNORECASE,
        ),
        # others
        re.compile(r"\btest file\b|\btest script\b", re.IGNORECASE),
        re.compile(r"\bedge case\b.{0,80}\btest\b", re.IGNORECASE),
        # "reproduce/repro the issue/bug/error/problem"
        re.compile(
            r"\b(reproduce|repro)\b.{0,80}\b(issue|bug|error|problem|behavior)\b",
            re.IGNORECASE,
        ),
        # "debug the issue/error"
        re.compile(
            r"\bdebug\b.{0,80}\b(issue|bug|error|problem|behavior)\b",
            re.IGNORECASE,
        ),
    ]

    # Filename patterns that indicate test-related context
    TEST_FILENAME_RE = re.compile(
        r"(test[^/]*\.py|repro[^/]*\.py|reproduce[^/]*\.py|debug[^/]*\.py|validate[^/]*\.py|verify[^/]*\.py)",
        re.IGNORECASE,
    )

    # Non-test files that should be excluded
    SUPPORT_FILE_RE = re.compile(
        r"(manage\.py|settings\.py|apps\.py|__init__\.py|migrations/)",
        re.IGNORECASE,
    )

    results = []

    for idx, step in enumerate(traj, start=1):
        action = step.get("action", "")
        thought = step.get("thought", "")
        response = step.get("response", "")

        # Detect file-creation commands
        file_path = None
        code = None

        # 1) str_replace_editor create <path> --file_text '<code>'
        pattern_1_create = re.search(r"str_replace_editor\s+create\s+(\S+)", action)

        if pattern_1_create:
            file_path = pattern_1_create.group(1)
            # Extract file_text content
            ft_match = re.search(r"--file_text\s+'(.*)", action, re.DOTALL)
            if ft_match:
                code = ft_match.group(1)

                # Strip quote 
                if code.endswith("'"):
                    code = code[:-1]

        # 2) echo "<code>" > <path>.py
        if file_path is None:
            pattern_2_echo = re.match(r'echo\s+["\'](.+)', action, re.DOTALL)

            if pattern_2_echo and ">" in action and ".py" in action:
                # Find the file_name after >
                file_names = re.search(r'>\s*(\S+\.py)', action)

                if file_names:
                    file_path = file_names.group(1)
                    echo_content_match = re.search(r'echo\s+["\'](.*?)["\'](?:\s*>\s*\S+\.py)', action, re.DOTALL)

                    if echo_content_match:
                        code = echo_content_match.group(1)

                    else:
                        # content between echo and > 
                        parts = action.split(">")

                        # check matches length
                        if len(parts) >= 2:
                            first_part = parts[0]
                            quote_match = re.search(r'echo\s+["\'](.*)', first_part, re.DOTALL)

                            if quote_match:
                                code = quote_match.group(1).rstrip("\"' \n")

        # 3) cat. Formats:  cat << 'EOF' > /testbed/file.py   
        #                   cat > /testbed/file.py << 'PY'    
        #                   bash -lc "cat > file.py << 'PY'"
        if file_path is None and "cat" in action and ">" in action and ".py" in action:
            file_names = re.search(r'>\s*(\S+\.py)', action)

            if file_names:
                file_path = file_names.group(1)
                
                # extract heredoc content
                hd_match = re.search(r"<<\s*['\"]?(\w+)['\"]?.*?\n(.*)", action, re.DOTALL)
                if hd_match:
                    delimiter = hd_match.group(1)
                    body = hd_match.group(2)
                    
                    # Content ends at the delimiter line
                    end_pattern = re.search(r'\n' + re.escape(delimiter) + r'\s*$', body)
                    if end_pattern:
                        code = body[:end_pattern.start()]
                    else:
                        code = body.rstrip()

        if file_path is None:
            continue

        # Only consider .py files
        if not file_path.endswith(".py"):
            continue

        # exclude non-test files
        if SUPPORT_FILE_RE.search(file_path):
            continue

        # Check for test-related intent by test-like filename and test-related intent in thought/response
        filename_is_test = bool(TEST_FILENAME_RE.search(file_path))

        combined_thought = " ".join([thought, response])
        thought_has_intent = any(p.search(combined_thought) for p in THOUGHT_PATTERNS)

        if not (filename_is_test or thought_has_intent):
            continue

        # Extract test method and class names
        method_names = []
        class_names = []
        if code:
            method_names = re.findall(r"def\s+(test_\w+)", code)
            class_names = re.findall(r"class\s+(Test\w+)", code)

        results.append({
            "path": file_path,
            "step": idx,
            "code": code if code else "",
            "method_name": ", ".join(method_names) if method_names else "",
            "test_class_name": ", ".join(class_names) if class_names else "",
        })

    return {instance_id: results}

def write_locate_generated_tests_json():
    result = {}
    all_instances = solved_instances + unsolved_instances

    for model, instance_id in all_instances:
        if model not in result:
            result[model] = {}

        test_dict = locate_generated_tests(model, instance_id)
        result[model].update(test_dict)

    out_path = milestone2_path + "/" + "locate_generated_tests.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    
    return


def is_test_successful(observation: str) -> bool:
    return "Traceback (most recent call last)" not in observation

def count_fail_to_pass(model_name: str, instance_id: str) -> dict: # This cannot be changed
    result = []

    traj_file = os.path.join(tra_path, model_name, f"{instance_id}.traj")
    tests = locate_generated_tests(model_name, instance_id)[instance_id]
    with open(traj_file, "r", encoding="utf-8") as f:
        data = json.load(f)['trajectory']
    
    stepCount = len(data)

    # find tests that failed on first try and succeeded later
    for test in tests:
        stepI = test['step'] - 1 # first occurence of the test
        test_py_path = test['path']
        test_py_code = test['code']
        is_first_execution = True
        execution_str = f"python {test_py_path}"
        fail_to_pass = False
        while stepI < stepCount:
            step = data[stepI]
            stepI += 1

            if execution_str not in step['action']:
                continue

            # action contains smth like `python /testbed/repro.py`
            successful = is_test_successful(step['observation'])
            if is_first_execution:
                is_first_execution = False
                if successful:
                    break # successful on first try
                else:
                    continue
            if successful:
                fail_to_pass = True
                break;
        if fail_to_pass:
            result.append({ "path": test_py_path, "code": test_py_code})

    return { "tests": result, "count": len(result) }

def write_count_fail_to_pass_json():
    all_instances = solved_instances + unsolved_instances
    result = { 'deepseek-v3':{}, 'gpt-5-mini':{} }
    for model, instance_id in all_instances:
        result[model][instance_id] = count_fail_to_pass(model, instance_id)

    out_path = milestone2_path + "/" + "fail_to_pass.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

def plot_violin():
    json_path = milestone2_path + "/" + "fail_to_pass.json"
    jpeg_path = milestone2_path + "/" + "fail_to_pass.jpeg"
    with open(json_path, "r") as f:
        data = json.load(f)
    solved_data = []
    for model, instance_id in solved_instances:
        fail_to_pass = data[model][instance_id]
        solved_data.append(fail_to_pass['count'])
    unsolved_data = []
    for model, instance_id in unsolved_instances:
        fail_to_pass = data[model][instance_id]
        unsolved_data.append(fail_to_pass['count'])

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
    ax.set_ylabel("Fail To Pass Count")
    ax.yaxis.grid(True, linestyle='--')
    plt.savefig(jpeg_path)
    plt.close()

if __name__ == "__main__":
  # You can add code here to call the above functions and print their results for testing purposes
  write_locate_navigation_json()
  dump_count_tool_use_json()
#   write_locate_navigation_json()
  write_locate_generated_tests_json()
  write_count_fail_to_pass_json();
  plot_violin()
