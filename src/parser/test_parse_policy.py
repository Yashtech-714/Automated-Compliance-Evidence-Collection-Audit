import pandas as pd
from parse_policy import parse_policy_documents
from pathlib import Path


def test_parser():
    """Test the policy parser."""
    script_dir = Path(__file__).parent.parent.parent
    input_file = script_dir / 'sample_data' / 'policy_documents.txt'
    
    df = parse_policy_documents(str(input_file))
    
    # Test 1: Check expected number of requirements
    assert len(df) == 9, f"Expected 9 requirements, got {len(df)}"
    print("✓ Test 1: Correct number of requirements (9)")
    
    # Test 2: Check all required columns exist
    required_cols = ['requirement_id', 'policy_name', 'requirement_text', 'scope', 'audit_frequency', 'frameworks']
    assert list(df.columns) == required_cols, f"Columns mismatch: {list(df.columns)}"
    print("✓ Test 2: All required columns present")
    
    # Test 3: Check no missing values
    assert df.isnull().sum().sum() == 0, "Missing values found in data"
    print("✓ Test 3: No missing values")
    
    # Test 4: Verify requirement ID format
    for req_id in df['requirement_id']:
        assert '-REQ' in req_id, f"Invalid requirement ID format: {req_id}"
    print("✓ Test 4: Requirement IDs properly formatted")
    
    # Test 5: Check policy names are extracted
    policies = df['policy_name'].unique()
    expected_policies = ['Data Encryption and Protection', 'Access Control and Identity Management', 'Audit Logging and Monitoring']
    assert len(policies) == 3, f"Expected 3 policies, got {len(policies)}"
    for policy in expected_policies:
        assert policy in policies, f"Policy '{policy}' not found"
    print("✓ Test 5: All 3 policies extracted")
    
    # Test 6: Verify specific content
    first_req = df.iloc[0]
    assert 'AES-256' in first_req['requirement_text'] or 'AES' in first_req['requirement_text'], "Encryption requirement missing"
    assert 'GDPR' in first_req['frameworks'], "GDPR mapping missing"
    print("✓ Test 6: Specific content validated")
    
    # Test 7: Display sample data
    print("\n" + "="*80)
    print("Sample Output (First 3 rows):")
    print("="*80)
    print(df.head(3).to_string(index=False))
    
    print("\n" + "="*80)
    print("All Requirements by Policy:")
    print("="*80)
    for policy in expected_policies:
        policy_df = df[df['policy_name'] == policy]
        print(f"\n{policy}: ({len(policy_df)} requirements)")
        for idx, row in policy_df.iterrows():
            print(f"  - {row['requirement_id']}: {row['requirement_text'][:60]}...")
    
    print("\n" + "="*80)
    print("✅ All tests passed!")
    print("="*80)


if __name__ == '__main__':
    test_parser()
