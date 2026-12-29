"""How many evaluation cases? Exact arithmetic for common questions."""
import math

Z_ALPHA, Z_POWER = 1.96, 0.84                            # 5% two-sided, 80% power


def wilson(passed, n, z=Z_ALPHA):
    p = passed / n
    centre, spread = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - spread) / (1 + z * z / n), (centre + spread) / (1 + z * z / n)


def independent(p1, p2):
    """Cases per arm, two separate samples."""
    return math.ceil((Z_ALPHA + Z_POWER) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2)


def paired(fixed, broken):
    """Cases when both versions run on the same inputs (fixed/broken are rates)."""
    diff, discordant = fixed - broken, fixed + broken
    return math.ceil((Z_ALPHA * math.sqrt(discordant)
                      + Z_POWER * math.sqrt(discordant - diff ** 2)) ** 2 / diff ** 2)


def corrected_pass_rate(observed, sensitivity, specificity):
    """Remove a judge's known error. Sensitivity: good answers it passes."""
    return (observed + specificity - 1) / (sensitivity + specificity - 1)


if __name__ == "__main__":
    print("80/100 passes, 95%% interval: %.2f to %.2f" % wilson(80, 100))
    print("20/20 passes,  95%% interval: %.2f to %.2f" % wilson(20, 20))
    print("80% vs 85%, separate samples:", independent(0.80, 0.85), "cases per arm")
    print("80% vs 85%, same cases (7% fixed, 2% broken):", paired(0.07, 0.02), "cases")
    print("judge reports 80%%; corrected: %.0f%%" % (100 * corrected_pass_rate(0.80, 0.95, 0.70)))
