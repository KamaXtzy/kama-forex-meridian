import bot
def test_momentum_flat():
    assert bot.momentum([100.0]*20) == 0.0
def test_momentum_up():
    assert bot.momentum([100.0+i for i in range(20)]) > 0
def test_day_decision():
    assert bot.day_decision(0.05) == "bank"
    assert bot.day_decision(-0.05) == "stop"
    assert bot.day_decision(0.0) == "trade"
def test_target_capped():
    assert abs(bot.target_fraction(0.05, 0.001)) <= bot.PER_SYMBOL_CAP + 1e-9
def test_slice_count_opening():
    # 0.6x equity opening: at least 3 slices, each at most 0.20x equity
    n = bot.slice_count(60_000, 100_000, opening=True)
    assert n >= 3 and 60_000 / n <= 20_000
def test_slice_count_flip():
    # a full flip can move 1.2x equity; slices still respect the cap
    n = bot.slice_count(-120_000, 100_000, opening=False)
    assert 120_000 / n <= 20_000
