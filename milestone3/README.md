## Task 2 Report

For Task 2, `batch_runner.py` was useless due to assumptions of directory structure. Task 1 prepares 20 graphs under `milestone3/graphs`, and it was much easier to run `TrajectoryAnalysisProcessor` directly with the following patch in `processor.py`

```python
# At the bottom of graph_analysis/processor.py
if __name__ == "__main__":
    processor = TrajectoryAnalysisProcessor(
        graphs_dir='../milestone3/graphs',
        output_dir='../milestone3'
    )
    processor.run()
```

Calling `python -m graph_analysis.processor` from the `graphectory` directory generates the required `trajectory_metrics.csv`

The following table demonstrates the 6 metrics on average for solved and unsolved instances.

| Resolution  | NodeCount   | TempEdgeCount | LoopCount  | AvgLoopLength | StructuralEdgeCount | StructuralBreadth |
| ----------- | ----------- | -----------   |----------- |-----------    |-----------          |----------- |
| solved      | 16.2        | 17.6          | 2          | 3.43          | 3.4                 | 3.2 |
| unsolved    | 30          | 41.26         | 31.8       | 5.35          | 1.73                | 2.866 |

We can observe that, on average, unsolved instances have significantly higher `NodeCount` and `TempEdgeCount`, indicating more attempts and actions compared to solved instances. For `LoopCount`, the unsolved instances have an average of around 30 repeated actions. This is due to one instance having 314 retries and another having 84. There is no significant difference in `StructuralEdgeCount` and `StructuralBreadth` between solved and unsolved instances.

## Task 3 Report

| Pattern               | Resolved | Unresolved |
| --------------------- | -------: | ---------: |
| repeat_failed_edit    |        1 |          3 |
| flip_flop             |        1 |          6 |
| scroll_behavior       |        3 |          5 |
| back_and_forth_switch |        0 |          0 |
| zoom_out              |        1 |          0 |
| abandonment           |        1 |          3 |

| Resolution | # Trajectories | Total Pattern Occurrences | Avg Patterns per Trajectory |
| ---------- | -------------: | ------------------------: | --------------------------: |
| resolved   |              5 |                         7 |                        1.40 |
| unresolved |             15 |                        17 |                        1.13 |

For Task 3, we collected the six inefficiency patterns from Graphectory and compared their appearance between the resolved and unresolved trajectories. Overall, the trend is not very clean in our sample. Some unresolved trajectories have several inefficiency patterns, but many unresolved trajectories also have no detected patterns at all. Because of this, the average number of patterns per trajectory is not higher for unresolved cases.

However, there is a trend that unresolved trajectories more often show patch-related inefficiency patterns, especially `flip_flop`, `repeat_failed_edit` and `abandonment`. These patterns suggest that the model makes unstable edits, retries failed changes, or leaves an edit direction without completing it. In contrast, resolved trajectories are more often clean, or only contains a lighter pattern such as `scroll_behavior`.

For `scroll_behavior`, it appeared in both resolved and unresolved trajectories, so it does not seem to be a strong failure signal by itself in this dataset. Also, `back_and_forth_switch` never appeared in our sample, and `zoom_out` only appeared once in a resolved case, so these two patterns don't show a significant trend here.

In conclusion, we don't observe one single inefficiency that always predicts failure. A more consistent signal is that combination of multiple patch-related inefficiency patterns in unresolved trajectories.

## Task 4 Report

For **`gpt-5-mini / pydata__xarray-4695`**, the detected inefficiencies are `repeat_failed_edit`, `flip_flop`, and `abandonment`. The key steps are **9, 10–15, 16–17, and 24–37**. At step 9, the agent makes a failed `str_replace` on `dataarray.py`. After that, it keeps going back to the same patch area with `sed`, `cp`, `perl`, and `grep` actions in steps 10 to 15, which suggests repeated unsuccessful editing around the same code region. Later, the trajectory also contains repeated `git` actions at steps 16, 17, and 33, and then shifts to creating and running `repro_loc.py` in steps 24 to 31 instead of converging on a final fix path. This is inefficient because the agent spends many steps around the same bug without stabilizing on one repair direction, and the later shift to reproduction activity suggests abandonment of the earlier patch direction.

For **`deepseek-v3 / django__django-11999`**, the detected inefficiency patterns are `flip_flop` and `scroll_behavior`. The main contributing steps are **4–6, 9–10, 16, and 19**. In the graph, the agent repeatedly views nearby parts of `__init__.py` and related files, including multiple ranges of `__init__.py` and `base.py`, which is a clear sign of repeated local scanning instead of focused localization. Then at step 16 it makes a failed `str_replace` on `__init__.py`, and only after more checks then it return with a successful `str_replace` at step 19. This is inefficient because the agent had already narrowed down the file, but still needed several overlapping views and multiple patch attempts before reaching a working edit. The back-and-forth between inspection and repair matches the `flip_flop` pattern and makes the trajectory longer than necessary.

For **`deepseek-v3 / matplotlib__matplotlib-26113`**, the detected inefficiencies are `repeat_failed_edit`, `scroll_behavior`, and `zoom_out`. The key steps are **1-5, 7, 8, 9-10**. At step 1-5 and step 9-10, the agent repeatedly views multiple ranges of `_axes.py`, which indicates repeated local scanning instead of precise localization. Also, the agent consecutively performs localization view nearby lines in the same file, which indicates a `scroll_behavior`. At step 7, the agent makes a failed `str_replace` on `_axes.py` and tries again immediately, suggesting the agent repeatedly fail editing the same code file. 

For **`deepseek-v3 / django__django-12774`**, the detected inefficiencies are `repeat_failed_edit` and `scroll_behavior`. The key steps are **34-36, 1, 39**. At step 34-36, the agents failed the first `str_replace` on `query.py`, and tried again after a reasoning step, but only to fail the same action. This indicates repeated unsuccessful editing in the same file and makes the trajectory longer without having any progress or information. At steps 1 and 39, the agent viewed the same file repeatedly in different ranges of lines, which indicates inefficient scanning instead of precise localization.

For **`gpt-5-mini / sympy__sympy-18698`**, the detected inefficiencies are `flip_flop` and `abandonment`. The key steps are **19, 29-32, 35, 47-50, 76, 84, 97-98, 110**. At steps 19, 29-32, and 35, the agent repeatedly changed its patching strategy in `sympy/polys/matrices/normalforms.py`. It first tried swapping columns when the pivot was zero, then switched to row swapping, then to gcd-based column combination, then back again to column-swapping variants. These edits all targeted the same pivot-selection logic but reflected different and competing hypotheses about the root cause, which is a clear flip_flop pattern. The same pattern appears again at steps 76, 84, and 97-98, where the agent moved away from the low-level polynomial HNF logic and instead patched `sympy/matrices/normalforms.py`, showing further oscillation between directions. The abandonment pattern is visible at steps 47-50, where the agent patched `sympy/matrices/normalforms.py` and then quickly restored files with git commands, dropping lines of reasoning before fully validating it. Overall, the trajectory spent many steps cycling between alternative fixes and abandoning partial progress, which prevented it from converging on a solution efficiently.