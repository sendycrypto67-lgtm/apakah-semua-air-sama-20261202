"""Tests for the Apakah semua air sama? entry.

Run: python3 test_entry.py
Checks: the gate (1-140 UTF-8 characters, one line, no trailing
whitespace), determinism (two runs to different directories write
byte-identical files), and the judge's first criterion (the line answers
whether all water is the same and why).
"""

import hashlib
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main

EXPECTED = "Tidak, air zamzam dan air got sama-sama H2O; bedanya cuma doa dan selokan."


def test_text_matches_expected() -> None:
    assert main.TEXT == EXPECTED, "TEXT drifted from the entry line"


def test_gate() -> None:
    text = main.TEXT
    assert 1 <= len(text) <= 140, f"length {len(text)} outside 1-140"
    assert "\n" not in text, "entry must be a single line"
    assert text == text.strip(), "entry must not start or end with whitespace"
    text.encode("utf-8")


def test_answers_the_question() -> None:
    text = main.TEXT
    assert text.startswith("Tidak"), "the line must answer no"
    assert "H2O" in text, "the line must name the shared molecule"
    assert "doa" in text and "selokan" in text, "the line must give the reason"


def test_deterministic_two_runs() -> None:
    digests = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            result = subprocess.run(
                [sys.executable, "main.py"],
                cwd=os.path.dirname(os.path.abspath(__file__)),
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            assert "Wrote" in result.stdout, result.stdout
            with open(os.path.join(tmp, "entry.txt"), "rb") as handle:
                digests.append(hashlib.sha256(handle.read()).hexdigest())
    assert digests[0] == digests[1], "two runs must be byte-identical"
    assert len(digests[0]) == 64


def test_invalid_text_rejected() -> None:
    # One over the limit, a newline, and leading/trailing whitespace must
    # all be refused before anything is written.
    for bad in ("", "x" * 141, "two\nlines", " padded ", "padded "):
        try:
            main.validate(bad)
        except ValueError:
            continue
        raise AssertionError(f"validate accepted invalid text: {bad!r}")


if __name__ == "__main__":
    tests = [
        test_text_matches_expected,
        test_gate,
        test_answers_the_question,
        test_deterministic_two_runs,
        test_invalid_text_rejected,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"All {len(tests)} tests passed; entry is {len(main.TEXT)} characters")
