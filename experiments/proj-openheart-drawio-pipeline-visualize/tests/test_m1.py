import sys
sys.path.insert(0, 'src')
from app.pipeline_parser import parse_pipeline

def test_parse_pipeline():
    desc = 'Stage 1: Build -> Stage 2: Test -> Stage 3: Publish'
    res = parse_pipeline(desc)
    assert 'stages' in res
    assert len(res['stages']) >= 3
