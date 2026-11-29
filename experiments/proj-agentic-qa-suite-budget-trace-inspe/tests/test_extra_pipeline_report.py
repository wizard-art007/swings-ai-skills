import sys
sys.path.insert(0, 'src')
from app.pipeline_reporter import generate_qa_pipeline_report


def test_report_structure_and_keys():
    prompts = ['Analyze flaky test log', 'Summarize build output']
    trace_steps = ['Runner detects failure', 'Runner forwards log to Analyzer']
    report = generate_qa_pipeline_report(prompts, trace_steps)

    assert report['total_tokens'] > 0
    assert 'summary' in report
    assert '@startuml' in report['sequence_diagram']
    assert '@enduml' in report['sequence_diagram']
    assert len(report['prompt_analysis']) == 2
    assert report['model'] == 'gpt-4'


def test_report_prompt_analysis_fields():
    prompts = ['Analyze flaky test log']
    trace_steps = ['Runner detects failure']
    report = generate_qa_pipeline_report(prompts, trace_steps)

    entry = report['prompt_analysis'][0]
    assert entry['prompt'] == 'Analyze flaky test log'
    assert 'agent_type' in entry
    assert entry['tokens'] > 0


def test_report_total_tokens_is_sum():
    prompts = ['Analyze flaky test log', 'Summarize build output']
    trace_steps = ['Runner detects failure']
    report = generate_qa_pipeline_report(prompts, trace_steps)

    expected = sum(e['tokens'] for e in report['prompt_analysis'])
    assert report['total_tokens'] == expected


def test_report_empty_prompts():
    prompts = []
    trace_steps = ['Runner detects failure', 'Runner forwards log to Analyzer']
    report = generate_qa_pipeline_report(prompts, trace_steps)

    assert report['total_tokens'] == 0
    assert report['prompt_analysis'] == []
    assert '@startuml' in report['sequence_diagram']
