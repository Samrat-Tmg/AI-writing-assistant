from checks import build_report, close_repeats, format_report, passive_sentences, repeated_words


def test_repeated_words_ignores_stopwords_and_short_words():
    text = "the shadow moved. the shadow stayed. shadow, always shadow, shadow " * 2
    result = dict(repeated_words(text, min_count=3))
    assert "shadow" in result
    assert "the" not in result


def test_repeated_words_respects_min_count():
    assert repeated_words("lantern lantern window", min_count=3) == []


def test_close_repeats_only_within_window():
    near = "She grabbed the lantern and the lantern swung."
    far = "lantern " + "river " * 0 + " ".join(f"w{i}x" for i in range(40)) + " lantern"
    assert [w for w, _ in close_repeats(near)] == ["lantern"]
    assert close_repeats(far) == []


def test_passive_detected():
    hits = passive_sentences("The door was opened by the wind. She opened the door.")
    assert len(hits) == 1
    assert "was opened" in hits[0][1]


def test_passive_irregular_and_adverb():
    assert passive_sentences("The letter was quickly written.")
    assert passive_sentences("He was taken away.")


def test_adjective_after_be_is_not_passive():
    assert passive_sentences("She was tired. He is scared.") == []


def test_report_on_empty_text():
    report = build_report("")
    assert report["words"] == 0
    assert report["passive_share"] == 0.0
    assert "Words: 0" in format_report(report)


def test_format_report_truncates_passive_list():
    text = " ".join(f"The door{i} was opened." for i in range(20))
    out = format_report(build_report(text), max_passive=3)
    assert "and 17 more" in out
