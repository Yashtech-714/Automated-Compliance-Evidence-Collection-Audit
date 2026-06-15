import re
import pandas as pd
from pathlib import Path
from typing import List, Dict


def parse_policy_documents(input_file: str) -> pd.DataFrame:
    """
    Parse policy documents and extract requirements into structured format.
    
    Args:
        input_file: Path to policy_documents.txt
        
    Returns:
        DataFrame with columns: requirement_id, policy_name, requirement_text, 
        scope, audit_frequency, frameworks
    """
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    requirements = []
    
    # Split by policy sections (identified by "POLICY:" marker)
    policy_blocks = re.split(r'^---', content, flags=re.MULTILINE)
    
    # track sequence numbers for each policy to produce unique prefixes (001, 002, ...)
    policy_seq: Dict[str, int] = {}
    seq_counter = 1

    for block in policy_blocks:
        block = block.strip()
        if not block:
            continue
            
        # Extract policy name and ID
        policy_name_match = re.search(r'POLICY:\s*(.+?)(?:\n|$)', block)
        policy_id_match = re.search(r'POLICY_ID:\s*(.+?)(?:\n|$)', block)
        
        if not policy_name_match or not policy_id_match:
            continue
            
        policy_name = policy_name_match.group(1).strip()
        policy_id = policy_id_match.group(1).strip()

        # assign a sequential numeric prefix to each policy (first seen -> 001, next -> 002, ...)
        if policy_id not in policy_seq:
            policy_seq[policy_id] = seq_counter
            seq_counter += 1
        policy_prefix = f"{policy_seq[policy_id]:03d}"
        
        # Find all requirements in this policy
        # Pattern: "REQUIREMENT N: text" followed by metadata lines
        requirement_pattern = r'REQUIREMENT\s+(\d+):\s*(.+?)(?=\n\s*-\s*Responsible:|$)'
        
        for req_match in re.finditer(requirement_pattern, block, re.DOTALL):
            req_num = req_match.group(1)
            req_text = req_match.group(2).strip()
            
            # Generate requirement ID using the policy sequence prefix
            requirement_id = f"{policy_prefix}-REQ{req_num}"
            
            # Extract metadata from the requirement section
            req_section_start = req_match.end()
            
            # Find the next requirement or end of block
            next_req = re.search(r'\nREQUIREMENT\s+\d+:', block[req_section_start:])
            if next_req:
                req_section_end = req_section_start + next_req.start()
            else:
                req_section_end = len(block)
            
            req_section = block[req_match.start():req_section_end]
            
            # Extract scope
            scope_match = re.search(r'(?:scope|Scope):\s*(.+?)(?:\n|$)', req_section)
            scope = scope_match.group(1).strip() if scope_match else ''
            
            # Extract audit frequency
            audit_freq_match = re.search(r'Audit Frequency:\s*(.+?)(?:\n|$)', req_section)
            audit_frequency = audit_freq_match.group(1).strip() if audit_freq_match else ''
            
            # Extract compliance mapping (frameworks)
            frameworks_match = re.search(r'Compliance Mapping:\s*(.+?)(?:\n|$)', req_section)
            frameworks = frameworks_match.group(1).strip() if frameworks_match else ''
            
            requirements.append({
                'requirement_id': requirement_id,
                'policy_name': policy_name,
                'requirement_text': req_text,
                'scope': scope,
                'audit_frequency': audit_frequency,
                'frameworks': frameworks
            })
    
    # Create DataFrame with proper column order
    df = pd.DataFrame(requirements)
    return df[['requirement_id', 'policy_name', 'requirement_text', 'scope', 'audit_frequency', 'frameworks']]


def main():
    """Main execution function."""
    # Define paths
    script_dir = Path(__file__).parent.parent.parent
    input_file = script_dir / 'sample_data' / 'policy_documents.txt'
    output_file = script_dir / 'requirements.csv'
    
    # Parse policy documents
    df = parse_policy_documents(str(input_file))
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    
    print(f"✓ Parsed {len(df)} requirements from {input_file.name}")
    print(f"✓ Output saved to {output_file.name}")
    print(f"\nSample output (first 3 rows):")
    print(df.head(3).to_string(index=False))
    
    return df


if __name__ == '__main__':
    main()
