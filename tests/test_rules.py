import pytest
from game.rules import Rules

def test_default_conway_rules():
    r = Rules()
    assert 3 in r.birth
    assert 2 in r.survival
    assert 3 in r.survival
    assert r.to_string() == "B3/S23"

def test_custom_rules():
    r = Rules(birth={3, 6}, survival={2, 3, 8})
    assert r.to_string() == "B36/S238"

def test_parse_rules():
    r = Rules.from_string("B36/S23")
    assert 3 in r.birth
    assert 6 in r.birth
    assert 2 in r.survival
    assert 3 in r.survival

def test_preset_rules():
    r = Rules.preset("highlife")
    assert r.to_string() == "B36/S23"
