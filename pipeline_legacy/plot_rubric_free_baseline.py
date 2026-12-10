from pathlib import Path
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data" / "rubric_free_baseline"))
from fig3_data import model_results

OUT_DIR = ROOT / "results" / "figures" / "generated"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.figure(figsize=(9, 9))
matplotlib.rcParams["xtick.direction"] = "in"
matplotlib.rcParams["ytick.direction"] = "in"
bwith = 0.25
ax = plt.gca()
ax.spines["bottom"].set_linewidth(bwith)
ax.spines["left"].set_linewidth(bwith)
ax.spines["top"].set_linewidth(bwith)
ax.spines["right"].set_linewidth(bwith)
ax.tick_params(width=bwith)
# plt.errorbar(model_results["masked_ordered"]["Year"],model_results["masked_ordered"]["Mean"],model_results["masked_ordered"]["Std"],label="GPT 4o")
# plt.errorbar(model_results["GPT o3"]["Year"],model_results["GPT o3"]["Mean"],model_results["GPT o3"]["Std"],label="GPT o3")
# plt.errorbar(model_results["Deepseek R1"]["Year"],model_results["Deepseek R1"]["Mean"],model_results["Deepseek R1"]["Std"],label="Deepseek R1")
# plt.errorbar(model_results["DeepSeek V3"]["Year"],model_results["DeepSeek V3"]["Mean"],model_results["DeepSeek V3"]["Std"],label="DeepSeek V3")
# plt.errorbar(model_results["Grok 3"]["Year"],model_results["Grok 3"]["Mean"],model_results["Grok 3"]["Std"],label="Grok 3")
plt.plot(model_results["masked_ordered"]["Year"], model_results["masked_ordered"]["Mean"], label="GPT 4o", linestyle='-', linewidth=2)
plt.fill_between(model_results["masked_ordered"]["Year"],
                    np.array(model_results["masked_ordered"]["Mean"]) - np.array(model_results["masked_ordered"]["Std"]),
                    np.array(model_results["masked_ordered"]["Mean"]) + np.array(model_results["masked_ordered"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["GPT o3"]["Year"], model_results["GPT o3"]["Mean"], label="GPT o3", linestyle='-', linewidth=2)
plt.fill_between(model_results["GPT o3"]["Year"],
                    np.array(model_results["GPT o3"]["Mean"]) - np.array(model_results["GPT o3"]["Std"]),
                    np.array(model_results["GPT o3"]["Mean"]) + np.array(model_results["GPT o3"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["Deepseek R1"]["Year"], model_results["Deepseek R1"]["Mean"], label="Deepseek R1", linestyle='-', linewidth=2)
plt.fill_between(model_results["Deepseek R1"]["Year"],
                    np.array(model_results["Deepseek R1"]["Mean"]) - np.array(model_results["Deepseek R1"]["Std"]),
                    np.array(model_results["Deepseek R1"]["Mean"]) + np.array(model_results["Deepseek R1"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["DeepSeek V3"]["Year"], model_results["DeepSeek V3"]["Mean"], label="DeepSeek V3", linestyle='-', linewidth=2)
plt.fill_between(model_results["DeepSeek V3"]["Year"],
                    np.array(model_results["DeepSeek V3"]["Mean"]) - np.array(model_results["DeepSeek V3"]["Std"]),
                    np.array(model_results["DeepSeek V3"]["Mean"]) + np.array(model_results["DeepSeek V3"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["Grok 3"]["Year"], model_results["Grok 3"]["Mean"], label="Grok 3", linestyle='-', linewidth=2)
plt.fill_between(model_results["Grok 3"]["Year"],
                    np.array(model_results["Grok 3"]["Mean"]) - np.array(model_results["Grok 3"]["Std"]),
                    np.array(model_results["Grok 3"]["Mean"]) + np.array(model_results["Grok 3"]["Std"]),
                    alpha=0.2)
plt.ylim([0,1])
plt.legend()
plt.savefig(OUT_DIR / "rubric_free_Figure3a.pdf")
plt.close()


plt.figure(figsize=(9, 9))
matplotlib.rcParams["xtick.direction"] = "in"
matplotlib.rcParams["ytick.direction"] = "in"
bwith = 0.25
ax = plt.gca()
ax.spines["bottom"].set_linewidth(bwith)
ax.spines["left"].set_linewidth(bwith)
ax.spines["top"].set_linewidth(bwith)
ax.spines["right"].set_linewidth(bwith)
ax.tick_params(width=bwith)
plt.plot(model_results["masked_ordered"]["Year"], model_results["masked_ordered"]["Mean"], label="masked_ordered", linestyle='-', linewidth=2)
plt.fill_between(model_results["masked_ordered"]["Year"],
                    np.array(model_results["masked_ordered"]["Mean"]) - np.array(model_results["masked_ordered"]["Std"]),
                    np.array(model_results["masked_ordered"]["Mean"]) + np.array(model_results["masked_ordered"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["masked_shuffled"]["Year"], model_results["masked_shuffled"]["Mean"], label="masked_shuffled", linestyle='-', linewidth=2)
plt.fill_between(model_results["masked_shuffled"]["Year"],
                    np.array(model_results["masked_shuffled"]["Mean"]) - np.array(model_results["masked_shuffled"]["Std"]),
                    np.array(model_results["masked_shuffled"]["Mean"]) + np.array(model_results["masked_shuffled"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["not_masked_ordered"]["Year"], model_results["not_masked_ordered"]["Mean"], label="not_masked_ordered", linestyle='-', linewidth=2)
plt.fill_between(model_results["not_masked_ordered"]["Year"],
                    np.array(model_results["not_masked_ordered"]["Mean"]) - np.array(model_results["not_masked_ordered"]["Std"]),
                    np.array(model_results["not_masked_ordered"]["Mean"]) + np.array(model_results["not_masked_ordered"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["not_masked_shuffled"]["Year"], model_results["not_masked_shuffled"]["Mean"], label="not_masked_shuffled", linestyle='-', linewidth=2)
plt.fill_between(model_results["not_masked_shuffled"]["Year"],
                    np.array(model_results["not_masked_shuffled"]["Mean"]) - np.array(model_results["not_masked_shuffled"]["Std"]),
                    np.array(model_results["not_masked_shuffled"]["Mean"]) + np.array(model_results["not_masked_shuffled"]["Std"]),
                    alpha=0.2)
plt.ylim([0,1])
plt.legend()
plt.savefig(OUT_DIR / "rubric_free_Figure3b.pdf")
plt.close()


plt.figure(figsize=(9, 9))
matplotlib.rcParams["xtick.direction"] = "in"
matplotlib.rcParams["ytick.direction"] = "in"
bwith = 0.25
ax = plt.gca()
ax.spines["bottom"].set_linewidth(bwith)
ax.spines["left"].set_linewidth(bwith)
ax.spines["top"].set_linewidth(bwith)
ax.spines["right"].set_linewidth(bwith)
ax.tick_params(width=bwith)
plt.plot(model_results["iid"]["Year"], model_results["iid"]["Mean"], label="iid", linestyle='-', linewidth=2)
plt.fill_between(model_results["iid"]["Year"],
                    np.array(model_results["iid"]["Mean"]) - np.array(model_results["iid"]["Std"]),
                    np.array(model_results["iid"]["Mean"]) + np.array(model_results["iid"]["Std"]),
                    alpha=0.2)
plt.plot(model_results["no noise"]["Year"], model_results["no noise"]["Mean"], label="no noise", linestyle='-', linewidth=2)
plt.ylim([0,1])
plt.legend()
plt.savefig(OUT_DIR / "rubric_free_Figure3c.pdf")
plt.close()


# calculate correlation between all model_results
num_models = len(model_results)
correlation_matrix = np.zeros((num_models, num_models))
model_names = list(model_results.keys())
for i in range(num_models):
    for j in range(num_models):
        if i != j:
            correlation_matrix[i, j] = np.corrcoef(model_results[model_names[i]]["Mean"], model_results[model_names[j]]["Mean"])[0, 1]
        else:
            correlation_matrix[i, j] = 1.0  # Correlation with itself is always 1
plt.figure(figsize=(9, 9))
matplotlib.rcParams["xtick.direction"] = "in"
matplotlib.rcParams["ytick.direction"] = "in"
bwith = 0.25
ax = plt.gca()
ax.spines["bottom"].set_linewidth(bwith)
ax.spines["left"].set_linewidth(bwith)
ax.spines["top"].set_linewidth(bwith)
ax.spines["right"].set_linewidth(bwith)
ax.tick_params(width=bwith)
plt.imshow(correlation_matrix, cmap='coolwarm', vmin=-1, vmax=1)
plt.colorbar()
plt.savefig(OUT_DIR / "rubric_free_Figure3d.pdf")
plt.close()