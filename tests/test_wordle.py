"""Unit tests for the Wordle game."""

from arcade.games import wordle


def test_game_has_name_and_description():
    assert wordle.NAME == "Wordle"
    assert "5-letter" in wordle.DESCRIPTION.lower()


def test_words_list_all_5_lowercase_alpha():
    for word in wordle.WORDS:
        assert len(word) == wordle.WORD_LENGTH
        assert word.isalpha()
        assert word.islower()


def test_evaluate_guess_all_correct():
    result = wordle.evaluate_guess("build", "build")
    assert result == [wordle.STATUS_CORRECT] * 5


def test_evaluate_guess_all_absent():
    result = wordle.evaluate_guess("zzzzz", "apple")
    assert result == [wordle.STATUS_ABSENT] * 5


def test_evaluate_guess_mixed_and_misplaced():
    # secret: "react", guess: "trace"
    # r: present, e: present, a: correct, c: correct, t: present
    result = wordle.evaluate_guess("trace", "react")
    assert result == [
        wordle.STATUS_PRESENT,
        wordle.STATUS_PRESENT,
        wordle.STATUS_CORRECT,
        wordle.STATUS_CORRECT,
        wordle.STATUS_PRESENT,
    ]


def test_evaluate_guess_duplicate_letters_handling():
    # secret: "speed" (two 'e's)
    # guess: "erase"
    # 1st 'e': present, 'r': absent, 'a': absent, 's': present, 2nd 'e': present
    res = wordle.evaluate_guess("erase", "speed")
    assert res[0] == wordle.STATUS_PRESENT
    assert res[4] == wordle.STATUS_PRESENT

    # secret: "apple" (two 'p's)
    # guess: "piper"
    # 1st 'p': present, 'i': absent, 2nd 'p': correct, 'e': present, 'r': absent
    res2 = wordle.evaluate_guess("piper", "apple")
    assert res2[0] == wordle.STATUS_PRESENT
    assert res2[2] == wordle.STATUS_CORRECT


def test_format_cell_and_guess():
    cell_correct = wordle.format_cell("a", wordle.STATUS_CORRECT)
    assert "[A]" in cell_correct

    cell_present = wordle.format_cell("b", wordle.STATUS_PRESENT)
    assert "[B]" in cell_present

    formatted = wordle.format_guess("apple", [wordle.STATUS_CORRECT] * 5)
    assert "[A]" in formatted
    assert "[P]" in formatted
    assert "[L]" in formatted
    assert "[E]" in formatted


def test_update_alphabet_status_prioritizes():
    status: dict[str, str] = {}
    wordle.update_alphabet_status(status, "speed", [wordle.STATUS_PRESENT] * 5)
    assert status["s"] == wordle.STATUS_PRESENT

    # If 's' becomes correct on next turn, it should upgrade
    wordle.update_alphabet_status(
        status, "stack", [wordle.STATUS_CORRECT, wordle.STATUS_ABSENT, wordle.STATUS_ABSENT, wordle.STATUS_ABSENT, wordle.STATUS_ABSENT]
    )
    assert status["s"] == wordle.STATUS_CORRECT

    # If 's' is absent in another position, it should NOT downgrade
    wordle.update_alphabet_status(
        status, "tests", [wordle.STATUS_ABSENT, wordle.STATUS_ABSENT, wordle.STATUS_ABSENT, wordle.STATUS_ABSENT, wordle.STATUS_ABSENT]
    )
    assert status["s"] == wordle.STATUS_CORRECT


def test_format_keyboard():
    status = {"a": wordle.STATUS_CORRECT, "b": wordle.STATUS_ABSENT}
    keyboard = wordle.format_keyboard(status)
    assert "Q" in keyboard
    assert "A" in keyboard


def test_score_for_values():
    assert wordle.score_for(False, 6) == 0
    assert wordle.score_for(True, 1) == 120
    assert wordle.score_for(True, 2) == 100
    assert wordle.score_for(True, 6) == 20


def test_play_first_attempt_win(monkeypatch):
    monkeypatch.setattr(wordle.random, "choice", lambda words: "async")
    inputs = ["async"]
    monkeypatch.setattr(wordle, "ask", lambda prompt: inputs.pop(0))

    score = wordle.play()
    assert score == 120


def test_play_loss_after_six_attempts(monkeypatch):
    monkeypatch.setattr(wordle.random, "choice", lambda words: "async")
    inputs = ["build", "cloud", "error", "event", "fetch", "graph"]
    monkeypatch.setattr(wordle, "ask", lambda prompt: inputs.pop(0))

    score = wordle.play()
    assert score == 0
