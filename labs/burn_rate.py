"""Error budgets and multi-window burn-rate alerts."""


def burn_rate(bad, total, slo):
    """1.0 spends the budget exactly over the SLO period; 14.4 spends 2% of 30 days in 1 h."""
    return (bad / total) / (1 - slo) if total else 0.0


def alert(long_window, short_window, slo, threshold):
    """The short window stops the alert paging after the problem has ended."""
    return all(burn_rate(*w, slo) >= threshold for w in (long_window, short_window))


if __name__ == "__main__":
    slo = 0.995                 # e.g. 99.5% of requests get a first token within 1 s
    print(f"allowed bad requests per million: {1e6 * (1 - slo):.0f}")
    # (bad, total) over 1 h and 5 min
    print("ongoing incident pages:", alert((9000, 100000), (800, 8000), slo, 14.4))
    print("recovered incident pages:", alert((9000, 100000), (10, 8000), slo, 14.4))
    print("hours to exhaust a 30-day budget at 14.4x:", round(30 * 24 / 14.4))
