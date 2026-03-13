#!/usr/bin/env python3
"""
Phase 16: Build Final Report Template
Generates formal bounty submission template for likely_valid findings only.
This template is for high-quality, validated findings ready for submission.
"""

import json
import argparse
from datetime import datetime
from pathlib import Path

def build_final_report(project, case_id, cases_file):
    """Build final report template for validated finding"""
    
    # Load cases
    with open(cases_file, 'r') as f:
        data = json.load(f)
    
    # Handle both list and dict formats
    if isinstance(data, list):
        cases = data
    else:
        cases = data.get('cases', [])
    
    # Find specific case
    case = None
    for c in cases:
        if c.get('case_id') == case_id:
            case = c
            break
    
    if not case:
        print(f"❌ Case {case_id} not found")
        return None
    
    # Check validation status
    validation_status = case.get('validation_status', 'pending')
    
    if validation_status not in ['likely_valid']:
        print(f"❌ Cannot generate final report for status: {validation_status}")
        print(f"   Only 'likely_valid' cases can proceed to final report")
        print()
        print(f"   Current status: {validation_status}")
        print()
        print(f"   To proceed:")
        print(f"   1. Complete validation checklist: data/validation/{project}_{case_id}_checklist.md")
        print(f"   2. Run: python3 scripts/update_validation_result.py \\")
        print(f"      --project {project} --case-id {case_id} --status likely_valid")
        return None
    
    # Build report
    report = generate_report_content(case)
    
    # Ensure output directory exists
    output_dir = Path("data") / "submissions"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Write report
    output_path = output_dir / f"final_{project}_{case_id}.md"
    with open(output_path, 'w') as f:
        f.write(report)
    
    return output_path

def generate_report_content(case):
    """Generate report content"""
    
    check = case.get('check', 'unknown')
    protocol_type = case.get('protocol_type', 'unknown')
    
    report = f"""# Bounty Submission: {case.get('title', 'Untitled')}

## Submission Checklist

Before submitting, verify:
- [ ] This finding has been validated as `likely_valid`
- [ ] PoC code is working and demonstrates the issue
- [ ] Impact is quantified with specific numbers
- [ ] Fix suggestion is practical and tested
- [ ] Report is clear for non-technical judges
- [ ] No duplicate exists (search performed)

---

## Title

{case.get('title', 'Untitled Finding')}

---

## Severity

**Level:** {map_severity(case)}  
**Justification:**
{build_severity_justification(case)}

---

## Scope Confirmation

**In-Scope Contract:** `{case.get('file', 'unknown')}`  
**Function:** `{case.get('function', 'unknown')}`  
**Line:** {case.get('line', 'unknown')}

**Scope Verification:**
- [ ] Contract is listed in contest README
- [ ] Function is not marked `out-of-scope`
- [ ] This finding is not in `mocks/` or `test/` directories
- [ ] Previous audits do not mention this issue

---

## Affected Component

**Component Type:** {protocol_type.upper()}  
**Role in Protocol:** {get_component_role(protocol_type)}

**Technical Details:**
- **Contract:** `{case.get('file', 'unknown').split('/')[-1] if '/' in case.get('file', '') else case.get('file', 'unknown')}`
- **Function:** `{case.get('function', 'unknown')}`
- **Vulnerability Type:** {check}

---

## Summary

{case.get('description', 'No description available')}

This finding was identified through automated triage of {case.get('project', 'unknown')}.
It involves a {check} pattern in the {protocol_type} component.

**Key Points:**
- Location: {case.get('file', 'unknown')}:{case.get('line', 'unknown')}
- Check Type: {check}
- Score: {case.get('score', 0)} (High-priority finding)

---

## Root Cause

Briefly describe the underlying issue. Be specific about:
- What assumption is violated
- What condition enables the vulnerability
- Why the current implementation is flawed

---

## Impact

**Technical Impact:**
Describe the technical consequence - what breaks?

**Economic Impact:**
Quantify the financial impact:
- Maximum extractable value
- Affected user count
- Protocol-wide implications

**Severity Matrix:**
| Factor | Assessment |
|--------|------------|
| Likelihood | [High/Medium/Low] |
| Impact | [Critical/High/Medium/Low] |
| Exploit Complexity | [Easy/Medium/Hard] |
| Preconditions | [None/Some/Many] |

---

## Conditions Required

**Prerequisites for exploitation:**
- [ ] List each condition
- [ ] e.g., "Attacker must have X token"
- [ ] e.g., "Specific contract state required"

**Attack Cost:**
- Minimum capital required: [amount]
- Gas cost per attempt: [estimate]

---

## Reproduction Notes

**Environment:**
- Network: [mainnet/testnet/fork]
- Block: [specific block number if relevant]
- Tools: [Foundry/Hardhat]

**PoC Contract:**
```solidity
// TODO: Add minimal PoC contract here
// This should demonstrate the vulnerability
// WITHOUT being a complete exploit

// Example structure:
// contract PoC {{
//     TargetProtocol target;
//     
//     function demonstrate() external {{
//         // Setup
//         // Action that triggers bug
//         // Assertion that bug exists
//     }}
// }}
```

**Steps to Reproduce:**
1. [Step 1]
2. [Step 2]
3. [Step 3]
4. [Observe expected behavior]

**Expected vs Actual:**
- **Expected:** [What should happen]
- **Actual:** [What actually happens due to bug]

---

## Evidence Checklist

**Code Evidence:**
- [ ] Vulnerable code location identified
- [ ] Root cause explained in code terms
- [ ] Similar vulnerable patterns found (if any)

**Test Evidence:**
- [ ] PoC demonstrates the issue
- [ ] Test passes on vulnerable version
- [ ] Test fails on fixed version (if fix exists)

**External References:**
- [ ] Similar vulnerabilities (CVEs, past reports)
- [ ] Industry best practices
- [ ] Protocol documentation references

---

## Suggested Remediation

**Proposed Fix:**
```solidity
// TODO: Add suggested fix code
// Should be copy-paste ready for developers
// Include comments explaining why this fixes the issue
```

**Rationale:**
Explain why this fix resolves the root cause

**Alternative Approaches:**
- [Option 1 with trade-offs]
- [Option 2 with trade-offs]

**Testing the Fix:**
- [ ] Fix does not break existing functionality
- [ ] Edge cases are handled
- [ ] Gas impact is acceptable

---

## Disclosure Notes

**Timeline:**
- Discovered: [date]
- Reported: [date]
- Contest End: [date]

**Contact:**
- Preferred: [method]
- Response time: [expected]

**Follow-up:**
- [ ] I will respond to questions within 24 hours
- [ ] I can provide additional clarification if needed
- [ ] I am willing to help verify the fix

---

## Additional Context

**Why This Wasn't Caught Earlier:**
Explain why automated tools / previous audits missed this

**Similar Findings:**
Reference any similar issues in other protocols

**Notes for Judges:**
Any context that helps non-technical judges understand

---

## Appendix: Original Triage Data

```json
{json.dumps(case, indent=2)}
```

---

*Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*  
*Validation Status: {case.get('validation_status', 'unknown')}*  
*Triage Score: {case.get('score', 0)}*

**This template is a starting point. Complete ALL TODO sections before submission.**
"""
    
    return report

def map_severity(case):
    """Map case severity to standard format"""
    severity = case.get('severity', 'unknown')
    score = case.get('score', 0)
    
    if severity == 'High' and score >= 2000:
        return 'High'
    elif severity == 'High' or (severity == 'Medium' and score >= 1500):
        return 'Medium'
    else:
        return 'Low'

def build_severity_justification(case):
    """Build severity justification"""
    protocol_type = case.get('protocol_type', 'unknown')
    check = case.get('check', 'unknown')
    score = case.get('score', 0)
    
    lines = []
    
    # Protocol context
    if protocol_type in ['bridge', 'vault', 'lending']:
        lines.append(f"- Protocol type ({protocol_type}) handles user funds directly")
    
    # Check type
    if 'reentrancy' in check.lower():
        lines.append("- Reentrancy can lead to direct fund loss")
    elif 'access' in check.lower():
        lines.append("- Access control failure enables unauthorized privileged operations")
    elif 'oracle' in check.lower():
        lines.append("- Oracle manipulation affects protocol-wide pricing")
    
    # Score
    lines.append(f"- Triage score {score} indicates significant risk")
    
    return "\n".join(lines)

def get_component_role(protocol_type):
    """Get component role description"""
    roles = {
        'bridge': 'Cross-chain asset transfer',
        'vault': 'User fund custody',
        'lending': 'Borrowing and lending markets',
        'oracle': 'Price feed and data provision',
        'amm': 'Automated market making',
        'staking': 'Reward distribution and staking',
        'governance': 'Protocol parameter control',
        'perpetual': 'Derivatives trading',
        'yield': 'Yield aggregation strategies',
        'nft': 'NFT minting and trading'
    }
    return roles.get(protocol_type, 'Protocol component')

def main():
    parser = argparse.ArgumentParser(
        description='Build final bounty submission template'
    )
    parser.add_argument('--project', required=True, help='Project name')
    parser.add_argument('--case-id', required=True, help='Case ID')
    parser.add_argument('--cases-file', required=True, 
                       help='Path to cases JSON file')
    
    args = parser.parse_args()
    
    output_path = build_final_report(args.project, args.case_id, args.cases_file)
    
    if output_path:
        print(f"✅ Final report template generated: {output_path}")
        print()
        print("Next steps:")
        print("1. Fill in all TODO sections")
        print("2. Develop working PoC")
        print("3. Quantify impact with numbers")
        print("4. Review with peer if possible")
        print("5. Submit to bounty platform")
    else:
        print("❌ Failed to generate final report")
        print("   Ensure case has 'likely_valid' validation status")

if __name__ == '__main__':
    main()
