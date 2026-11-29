import sys
sys.path.insert(0, 'src')
from app.pipeline_reporter import generate_qa_pipeline_report

def test_generate_qa_pipeline_report():
    prompts = ['Analyze flaky test log']
    trace_steps = ['Runner detects failure', 'Runner forwards log to Analyzer']
    report = generate_qa_pipeline_report(prompts, trace_steps)
    assert report['total_tokens'] > 0
    assert 'summary' in report
    assert '@startuml' in report['sequence_diagram']
    assert len(report['prompt_analysis']) == 1
