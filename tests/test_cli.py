import pytest
from cli import parse_args

def test_queue_source():
    config = parse_args(["-rq", "q1", "-dwt", "t1"])
    assert config.request_queue == "q1"
    assert config.request_bucket is None

def test_bucket_source_still_works():
    config = parse_args(["-rb", "b1", "-wb", "w1"])
    assert config.request_bucket == "b1"
    assert config.request_queue is None

def test_bucket_and_queue_together_rejected():
    with pytest.raises(SystemExit):
        parse_args(["-rb", "b1", "-rq", "q1", "-dwt", "t1"])

def test_source_is_required():
    with pytest.raises(SystemExit):
        parse_args(["-dwt", "t1"])

def test_profile_defaults_to_none():
    assert parse_args(["-rq", "q1", "-dwt", "t1"]).profile is None