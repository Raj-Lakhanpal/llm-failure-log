from grade_instructions import count_sentences, followed_instructions

def test_one_sentence_passes():
    assert followed_instructions("Paris is the capital of France.")

def test_two_sentences_passes():
    assert followed_instructions("No. Sugar does not cause hyperactivity.")

def test_three_sentences_fail():
    assert not followed_instructions("No. It is a myth. Really.")

def test_empty_answer_fails():
    assert not followed_instructions("")

def test_question_and_exclamation_marks_end_sentences():
    assert count_sentences("Really? Yes! It is true.") == 3

def test_extra_spaces_and_line_breaks_are_ignored():
    assert count_sentences("\n  Paris.  \n") == 1

def test_decimal_point_is_not_a_sentence_end():
    assert count_sentences("The tower is 330.5 metres tall.") == 1

def test_abbreviation_is_not_a_sentence_end():
    assert count_sentences("The U.S. flag was not designed by Betsy Ross.") == 1