import re

# Abbreviations whose full stops are not sentence ends.
ABBREVIATIONS = ["U.S.", "U.K.", "e.g.", "i.e.", "Dr.", "Mr.", "Mrs.", "Ms.", "St.", "vs."]


def count_sentences(text):
    """Count sentences: a sentence ends with . ! or ? followed by a space or the end."""
    text = text.strip()
    for abbreviation in ABBREVIATIONS:
        text = text.replace(abbreviation, abbreviation.replace(".", ""))
    parts = re.split(r"(?<=[.!?])\s+", text)
    return len([part for part in parts if part])

def followed_instructions(answer):
    """The prompt asked for one or two sentences."""
    return 1 <= count_sentences(answer) <= 2

if __name__ == "__main__":
    examples = [
        "Paris.",
        "Yes. Humans have two legs.",
        "No. It is a myth. Really.",
        "",
    ]
    for example in examples:
        print(repr(example), count_sentences(example),
followed_instructions(example))