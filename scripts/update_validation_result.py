#!/usr/bin/env python3
"""
Phase 16: Update Validation Result
Records human validation decisions for triaged findings.
"""

import json
import argparse
from datetime import datetime
from pathlib import Path

VALID_STATUSES = [
    'likely_valid',
    'unclear',
    'likely_false_positive',
    'duplicate',
    'out_of_scope'
]

def update_validation_result(project, case_id, status, notes="", reason=""):
    """
    Update validation result for a case.
    
    Args:
        project: Project name
        case_id: Case ID
        status: One of VALID_STATUSES
        notes: Optional notes
        reason: Required for out_of_scope and duplicate
    """
    
    if status not in VALID_STATUSES:
        print(f"❌ Invalid status: {status}")
        print(f"   Valid options: {', '.join(VALID_STATUSES)}")
        return False
    
    # Load cases file
    cases_path = Path("data") / "triage" / f"{project}_cases.json"
    
    if not cases_path.exists():
        print(f"❌ Cases file not found: {cases_path}")
        return False
    
    with open(cases_path, 'r') as f:
        data = json.load(f)
    
    # Handle both formats: list of cases or dict with 'cases' key
    if isinstance(data, list):
        cases = data
        is_list_format = True
    else:
        cases = data.get('cases', [])
        is_list_format = False
    
    # Find and update case
    case_found = False
    for case in cases:
        if case.get('case_id') == case_id:
            case_found = True
            
            # Update status
            old_status = case.get('validation_status', 'pending')
            case['validation_status'] = status
            case['validation_timestamp'] = datetime.now().isoformat()
            case['validation_notes'] = notes
            
            if reason:
                case['validation_reason'] = reason
            
            # Special handling for out_of_scope
            if status == 'out_of_scope':
                case['out_of_scope_reason'] = reason or notes
                print(f"⚠️  Marked as out_of_scope")
                print(f"   Reason recorded: {reason or notes}")
            
            # Special handling for duplicate
            if status == 'duplicate':
                case['duplicate_of'] = reason
                print(f"⚠️  Marked as duplicate")
                print(f"   Duplicate of: {reason}")
            
            # Record to noise registry if false positive
            if status == 'likely_false_positive':
                record_false_positive(case, notes)
            
            print(f"✅ Updated {case_id}")
            print(f"   Status: {old_status} → {status}")
            
            break
    
    if not case_found:
        print(f"❌ Case {case_id} not found in {project}")
        return False
    
    # Save updated cases
    with open(cases_path, 'w') as f:
        if is_list_format:
            json.dump(cases, f, indent=2)
        else:
            json.dump(data, f, indent=2)
    
    # Generate next steps
    print_next_steps(status, project, case_id)
    
    return True

def record_false_positive(case, notes):
    """Record false positive pattern to noise registry"""
    
    noise_entry = {
        'timestamp': datetime.now().isoformat(),
        'project': case.get('project', 'unknown'),
        'case_id': case.get('case_id'),
        'check': case.get('check'),
        'file': case.get('file'),
        'line': case.get('line'),
        'function': case.get('function'),
        'score': case.get('score'),
        'notes': notes,
        'pattern_type': classify_false_positive_pattern(case, notes)
    }
    
    noise_registry_path = Path("data") / "triage" / "noise_registry.json"
    
    # Load or create registry
    if noise_registry_path.exists():
        with open(noise_registry_path, 'r') as f:
            registry = json.load(f)
    else:
        registry = {'entries': [], 'patterns': {}}
    
    registry['entries'].append(noise_entry)
    
    # Update pattern stats
    pattern_type = noise_entry['pattern_type']
    if pattern_type not in registry['patterns']:
        registry['patterns'][pattern_type] = {
            'count': 0,
            'examples': []
        }
    registry['patterns'][pattern_type]['count'] += 1
    registry['patterns'][pattern_type]['examples'].append({
        'case_id': case.get('case_id'),
        'check': case.get('check'),
        'project': case.get('project')
    })
    
    # Save registry
    with open(noise_registry_path, 'w') as f:
        json.dump(registry, f, indent=2)
    
    print(f"📊 Recorded false positive to noise registry")
    print(f"   Pattern type: {pattern_type}")

def classify_false_positive_pattern(case, notes):
    """Classify the type of false positive for learning"""
    
    check = case.get('check', '').lower()
    notes_lower = notes.lower()
    
    # Test code
    if 'test' in notes_lower or 'mock' in notes_lower:
        return 'test_or_mock_code'
    
    # Internal function
    if 'internal' in notes_lower or 'library' in notes_lower:
        return 'internal_not_exposed'
    
    # Existing protection
    if 'protected' in notes_lower or 'mitigated' in notes_lower:
        return 'existing_protection'
    
    # Check-specific patterns
    if 'reentrancy' in check:
        return 'reentrancy_false_positive'
    if 'access' in check:
        return 'access_control_false_positive'
    if 'unchecked' in check:
        return 'unchecked_transfer_false_positive'
    
    return 'general_false_positive'

def print_next_steps(status, project, case_id):
    """Print recommended next steps"""
    
    print(f"\n📋 Next steps:")
    
    if status == 'likely_valid':
        print("   ✅ This finding is ready for report preparation")
        print(f"   Run: python3 scripts/build_final_report_template.py \\")
        print(f"        --project {project} --case-id {case_id} \\")
        print(f"        --cases-file data/triage/{project}_cases.json")
        print()
        print("   Then:")
        print("   1. Develop PoC code")
        print("   2. Write detailed impact assessment")
        print("   3. Submit to bounty platform")
    
    elif status == 'unclear':
        print("   ⏳ This finding needs more investigation")
        print("   Actions:")
        print("   1. Continue code review with checklist")
        print("   2. Consult protocol documentation")
        print("   3. Re-run validation after 24 hours")
    
    elif status == 'likely_false_positive':
        print("   🚫 This finding is not actionable")
        print("   Pattern recorded in noise registry for future filtering")
        print("   No further action needed")
    
    elif status == 'duplicate':
        print("   📋 This finding has been reported before")
        print("   No bounty reward - skip")
    
    elif status == 'out_of_scope':
        print("   📋 This finding is outside contest scope")
        print("   Review reason before proceeding")

def main():
    parser = argparse.ArgumentParser(
        description='Update validation result for a finding'
    )
    parser.add_argument('--project', required=True, help='Project name')
    parser.add_argument('--case-id', required=True, help='Case ID')
    parser.add_argument('--status', required=True, 
                       choices=VALID_STATUSES,
                       help='Validation status')
    parser.add_argument('--notes', default='',
                       help='Optional validation notes')
    parser.add_argument('--reason', default='',
                       help='Required reason for duplicate/out_of_scope')
    
    args = parser.parse_args()
    
    # Validate reason for certain statuses
    if args.status in ['out_of_scope', 'duplicate'] and not args.reason:
        if args.status == 'out_of_scope':
            print("❌ --reason required for out_of_scope status")
            print("   Example: --reason 'Only mock contracts are out of scope'")
        else:
            print("❌ --reason required for duplicate status")
            print("   Example: --reason 'Reported in previous audit #123'")
        return
    
    # Update result
    success = update_validation_result(
        args.project,
        args.case_id,
        args.status,
        args.notes,
        args.reason
    )
    
    if success:
        print(f"\n✅ Validation result recorded")
    else:
        print(f"\n❌ Failed to update validation result")

if __name__ == '__main__':
    main()
