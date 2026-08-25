"""
Basic unit tests for the fingerprint matching engine.
Run with:  pytest tests/test_matcher.py -v
"""
import numpy as np
import pytest

from app.fingerprint import matcher


def _make_pattern(theta, freq, seed, size=200, noise=0.25):
    rng = np.random.default_rng(seed)
    xs, ys = np.meshgrid(np.arange(size), np.arange(size))
    grating = np.sin(freq * (xs * np.cos(theta) + ys * np.sin(theta)))
    n = rng.normal(0, noise, size=(size, size))
    img = grating + n
    img = ((img - img.min()) / (img.max() - img.min()) * 255).astype(np.uint8)
    return img


def test_descriptor_extraction_returns_features():
    img = _make_pattern(0.5, 0.25, seed=1)
    desc = matcher.extract_descriptor_from_array(img)
    assert desc is not None
    assert desc.shape[1] == 32  # ORB descriptor length


def test_genuine_pair_scores_higher_than_impostor_pair():
    same_a = _make_pattern(0.5, 0.25, seed=1)
    same_b = _make_pattern(0.52, 0.252, seed=2)  # same "subject", slightly different capture
    other = _make_pattern(2.1, 0.18, seed=3)     # different subject

    d1 = matcher.extract_descriptor_from_array(same_a)
    d2 = matcher.extract_descriptor_from_array(same_b)
    d3 = matcher.extract_descriptor_from_array(other)

    genuine_score = matcher.compare_descriptors(d1, d2)
    impostor_score = matcher.compare_descriptors(d1, d3)

    assert genuine_score >= impostor_score


def test_serialize_deserialize_round_trip():
    img = _make_pattern(1.0, 0.2, seed=4)
    desc = matcher.extract_descriptor_from_array(img)
    raw = matcher.serialize_descriptor(desc)
    restored = matcher.deserialize_descriptor(raw)
    assert np.array_equal(desc, restored)


def test_empty_descriptor_handled_gracefully():
    blank = np.zeros((100, 100), dtype=np.uint8)
    desc = matcher.extract_descriptor_from_array(blank)
    score = matcher.compare_descriptors(desc, desc)
    assert score == 0.0 or score >= 0.0  # should not raise


def test_identify_returns_best_match_above_threshold():
    a = _make_pattern(0.5, 0.25, seed=1)
    b = _make_pattern(2.1, 0.18, seed=3)
    da = matcher.extract_descriptor_from_array(a)
    db = matcher.extract_descriptor_from_array(b)

    candidates = [
        matcher.MatchCandidate(voter_id=1, voter_name="Alice", descriptor=da),
        matcher.MatchCandidate(voter_id=2, voter_name="Bob", descriptor=db),
    ]
    outcome = matcher.identify(da, candidates, threshold=0.0)
    assert outcome.matched is True
    assert outcome.voter_id == 1
