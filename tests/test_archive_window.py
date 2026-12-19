from app.archive import RecentWindow


def test_observe_after_window_reset_does_not_raise():
    w = RecentWindow()
    w._started -= 1000

    for _ in range(30):
        result = w.observe(5)
        assert result is None or isinstance(result, float)


def test_observe_on_third_call_reset_boundary_does_not_raise():
    w = RecentWindow()
    w._calls = 2
    w._started -= 1000

    result = w.observe(5)
    assert result is None or isinstance(result, float)
