import sys
sys.path.insert(0, 'src')
from app.browser_flow import export_test_bundle

def test_export_test_bundle():
    description = 'Open app -> Login -> Click settings -> Save changes'
    bundle = export_test_bundle(description)
    assert 'spec' in bundle
    assert 'mermaid_source' in bundle
    assert 'kroki_url' in bundle
