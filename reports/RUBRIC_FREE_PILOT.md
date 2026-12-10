# Archived rubric-free scoring across three firms

The Bloomberg illustration in Section 4.2 tested rubric-free scores under different model and prompt conditions. Three archived cases extend the randomized-order condition to other firms. The pilot processed all 11 year slots for one firm in a single prompt, with explicit years masked and the slots shuffled. The archived notebook specifies `gpt-4o` at temperature 0 for both rubric-free scoring and extraction of the numerical scores from the model's answer.

| Firm | Complete runs / archived runs | Nonmissing scores / archived slots | Scores analyzed | Mean within-year SD | Largest within-year range |
|---|---:|---:|---:|---:|---:|
| ABM Industries Inc | 9 / 10 | 99 / 110 | 99 | 0.1099 | 0.40 |
| Danfoss | 10 / 10 | 110 / 110 | 110 | 0.0931 | 0.40 |
| Domingues Paes Empresa de Seguranca | 4 / 10 | 104 / 110 | 44 | 0.0758 | 0.50 |

Each firm had ten distinct orderings. The archive maps returned scores to years by position, so a missing score could shift later values onto the wrong years. We excluded every run with a missing score before calculating variability. For each firm, we calculated the sample standard deviation and range of its scores across complete runs within each year. The table averages the 11 standard deviations and reports the largest of the 11 ranges on the original 0–1 scale. The [aggregate CSV](../results/tables/rubric_free_pilot_summary.csv) also gives the median range.

The spread reflects combined prompt-order and scoring variability for these three cases. Distinguishing those sources would require repeat runs with fixed input order. Measuring stability of the main pipeline would require repeat runs with the master rubric. Year slots denote positions in the historical prompt. The archive records scores for those slots, while assessing response coverage would require examining the original prompts.

## Reproduce from the original archive

The inputs are `archived_20250525/Data/year_list_llm_ABM INDUSTRIES INC_try.txt`, `archived_20250525/Data/year_list_llm_DANFOSS_try.txt`, and `archived_20250525/Data/year_list_llm_DOMINGUES PAES EMPRESA DE SEGURANCA_try.txt` in the original `CDP-project` tree. The corresponding historical code is in `archived_20250525/Batch_test_for_compnaies_runs_final_hh.ipynb`, in the rubric-free scoring loop that writes `year_list_llm_*_try.txt`. The archive records the model family without a pinned snapshot.

From the public repository root, run the [analysis script](../scripts/analyze_rubric_free_pilot.py) with the path to the archive's `Data` folder. It reads only the three saved score logs and writes the aggregate CSV.

```bash
python scripts/analyze_rubric_free_pilot.py "/path/to/CDP-project/archived_20250525/Data"
```
