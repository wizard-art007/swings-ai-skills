import sys
sys.path.insert(0, 'src')
from app.contract_validator import validate_feature_contracts

def test_validate_feature_contracts():
    feature_text = '''
    Feature: User API Verification
    Scenario: Fetch user profile
      Given path '/users/1'
      When method get
      Then status 200
      And match response == { id: '#number', name: '#string' }
    '''
    responses = {
        'Fetch user profile': {'id': 101, 'name': 'Alice'}
    }
    report = validate_feature_contracts(feature_text, responses)
    assert report['total_scenarios'] == 1
    assert report['scenarios'][0]['name'] == 'Fetch user profile'
    assert report['scenarios'][0]['matched'] is True
