import matplotlib.pyplot as plt

naive_rate = 0.020
corrected_rate = 0.000

labels = [
    "Naive",
    "Corrected",
]

values = [
    naive_rate,
    corrected_rate,
]

plt.figure(figsize=(6, 4))

bars = plt.bar(
    labels,
    values,
)

for bar in bars:
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height + 0.001,
        f"{height:.3f}",
        ha="center",
    )

plt.ylabel("False Positive Rate")

plt.title(
    "Sequential Testing:\n"
    "Naive Peeking vs Corrected Boundary"
)

plt.ylim(0, max(values) + 0.01)

plt.tight_layout()

plt.savefig(
    "docs/sequential_peeking_comparison.png",
    dpi=160,
)

plt.close()

print(
    "Saved docs/sequential_peeking_comparison.png"
)