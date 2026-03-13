#!/usr/bin/env python3
"""
Phase 16: Build Validation Checklist for High-Score Findings
Generates a structured checklist for human validation of triaged findings.
"""

import json
import sys
import os
import argparse
from datetime import datetime
from pathlib import Path

# Config paths
VALIDATION_DIR = Path("data") / "validation"


def load_case(case_file):
    """Load case data"""
    with open(case_file, 'r') as f:
        return json.load(f)


def get_protocol_description(case):
    """Get protocol type description"""
    protocol_type = case.get('protocol_type', 'unknown')
    protocol_risk = case.get('protocol_risk', 'medium')
    
    descriptions = {
        'bridge': {
            'high': "Cross-chain asset transfer protocol handling high-value transactions",
            'medium': "Bridge contract with cross-chain functionality",
            'low': "Bridge utility contract"
        },
        'vault': {
            'high': "User deposit vault managing significant TVL",
            'medium': "Asset custody vault",
            'low': "Vault interface or utility"
        },
        'lending': {
            'high': "Lending protocol with liquidation mechanics",
            'medium': "Lending market or pool",
            'low': "Lending calculator or helper"
        },
        'oracle': {
            'high': "Price feed or oracle with direct impact on user funds",
            'medium': "Oracle data consumer",
            'low': "Oracle interface"
        },
        'amm': {
            'high': "DEX AMM handling large trading volumes",
            'medium': "AMM pool or router",
            'low': "AMM math library"
        },
        'staking': {
            'high': "Staking contract managing significant rewards",
            'medium': "Staking pool",
            'low': "Staking helper"
        },
        'governance': {
            'high': "Governance controlling protocol parameters",
            'medium': "Governance token or voting",
            'low': "Governance interface"
        },
        'perpetual': {
            'high': "Perpetual futures with leverage and funding",
            'medium': "Perp market or position manager",
            'low': "Perp math library"
        },
        'yield': {
            'high': "Yield aggregator with complex strategies",
            'medium': "Yield farming vault",
            'low': "Yield calculator"
        },
        'nft': {
            'high': "NFT marketplace handling high-value trades",
            'medium': "NFT contract or collection",
            'low': "NFT utility"
        }
    }
    
    return descriptions.get(protocol_type, {}).get(protocol_risk, f"{protocol_type} contract")


def check_sensitive_operations(case):
    """Check if finding involves sensitive operations"""
    check = case.get('check', '').lower()
    file_content_indicator = case.get('file', '').lower()
    
    sensitive_ops = []
    
    # Check type based flags
    if 'reentrancy' in check:
        sensitive_ops.append(('external-call', 'Function makes external calls - check for reentrancy guards'))
    if 'transfer' in check or 'send' in check or 'call' in check:
        sensitive_ops.append(('transfer', 'ETH/token transfers present - verify recipient validation'))
    if 'mint' in check or 'mint' in file_content_indicator:
        sensitive_ops.append(('mint', 'Token minting operations - check access controls'))
    if 'burn' in check or 'burn' in file_content_indicator:
        sensitive_ops.append(('burn', 'Token burning operations - verify authorized burning'))
    if 'bridge' in check or 'bridge' in file_content_indicator:
        sensitive_ops.append(('bridge', 'Cross-chain operations - verify bridge security'))
    if 'oracle' in check or 'price' in check:
        sensitive_ops.append(('oracle', 'Price/oracle operations - check manipulation resistance'))
    
    if not sensitive_ops:
        sensitive_ops.append(('none', 'No obvious sensitive operations - verify manually'))
    
    return sensitive_ops


def suggest_protection_checks(case):
    """Suggest protection mechanisms to verify"""
    check = case.get('check', '').lower()
    protocol_type = case.get('protocol_type', '')
    
    protections = []
    
    # Common protections by check type
    if 'reentrancy' in check:
        protections.extend([
            ('modifier', 'nonReentrant modifier'),
            ('pattern', 'Checks-Effects-Interactions pattern'),
            ('mutex', 'Reentrancy mutex/lock')
        ])
    if 'access' in check or 'ownable' in check:
        protections.extend([
            ('modifier', 'onlyOwner / authorized roles'),
            ('check', 'Proper access validation')
        ])
    if 'transfer' in check or 'send' in check:
        protections.extend([
            ('validation', 'Amount validation before transfer'),
            ('return', 'Return value checking'),
            ('reentrancy', 'CEI pattern for external calls')
        ])
    
    # Protocol-specific protections
    if protocol_type == 'bridge':
        protections.extend([
            ('bridge', 'Bridge mint/burn authorization'),
            ('chain', 'Chain-specific validation'),
            ('rate-limit', 'Rate limiting on large transfers')
        ])
    if protocol_type == 'oracle':
        protections.extend([
            ('staleness', 'Staleness checks'),
            ('bounds', 'Price deviation bounds'),
            ('TWAP', 'TWAP or aggregation')
        ])
    if protocol_type == 'amm':
        protections.extend([
            ('slippage', 'Slippage protection'),
            ('K-invariant', 'Constant product preservation'),
            ('flash', 'Flash loan protection')
        ])
    
    if not protections:
        protections.append(('general', 'Standard access controls and input validation'))
    
    return protections


def calculate_likelihood_indicators(case):
    """Calculate indicators for likely_valid, unclear, or false_positive"""
    score = case.get('score', 0)
    protocol_risk = case.get('protocol_risk', 'medium')
    check = case.get('check', '')
    
    indicators = {
        'likely_valid': [],
        'likely_false_positive': [],
        'unclear': []
    }
    
    # Positive indicators (likely valid)
    if score >= 2000:
        indicators['likely_valid'].append("High score (≥2000) from triage algorithm")
    if protocol_risk == 'high':
        indicators['likely_valid'].append("High-risk protocol type")
    if 'reentrancy' in check.lower():
        indicators['likely_valid'].append("Reentrancy typically has clear exploit patterns")
    if 'unchecked' in check.lower():
        indicators['likely_valid'].append("Unchecked transfers often exploitable")
    
    # Negative indicators (likely false positive)
    if score < 800:
        indicators['likely_false_positive'].append("Low score suggests scanner noise")
    if 'library' in case.get('file', '').lower() and 'internal' in check.lower():
        indicators['likely_false_positive'].append("Internal library function may not be exposed")
    if check.lower().endswith('-no-effects') or check.endswith('-low-impact'):
        indicators['likely_false_positive'].append("Low-impact finding type")
    
    # Unclear indicators
    if 800 <= score < 1500:
        indicators['unclear'].append("Medium score requires context")
    if 'access' in check.lower():
        indicators['unclear'].append("Access control issues depend on business logic")
    if protocol_risk == 'medium':
        indicators['unclear'].append("Medium-risk protocol - impact assessment needed")
    
    return indicators


def build_checklist(project, case_id, case_data):
    """Build validation checklist content"""
    
    protocol_desc = get_protocol_description(case_data)
    sensitive_ops = check_sensitive_operations(case_data)
    protections = suggest_protection_checks(case_data)
    indicators = calculate_likelihood_indicators(case_data)
    
    checklist = f"""# Validation Checklist: {case_id}

## Finding Overview

**Project:** {project}  
**Case ID:** {case_id}  
**File:** `{case_data.get('file', 'N/A')}`  
**Function:** `{case_data.get('function', 'N/A')}`  
**Line:** {case_data.get('line', 'N/A')}  
**Check:** {case_data.get('check', 'unknown')}  
**Score:** {case_data.get('score', 0)}  
**Status:** {case_data.get('status', 'unknown')}

**Protocol Context:** {protocol_desc}

---

## Why This Was High-Scored

**Score Breakdown:**
- Base Score: {case_data.get('base_score', case_data.get('score', 0))}
- Protocol Weight: {case_data.get('protocol_weight', 1.0)} ({case_data.get('protocol_type', 'unknown')})
- Check Weight: {case_data.get('check_weight', 1.0)}
- File Weight: {case_data.get('file_weight', 1.0)}

**Scoring Reason:**
{build_score_reason(case_data)}

---

## Pre-Validation Requirements

**Must be completed before starting:**
- [ ] Review project contest README for in-scope contracts
- [ ] Check contest end date (still open for submissions?)
- [ ] Verify this contract is in `contracts/` folder (not `test/` or `mocks/`)
- [ ] Review known issues / pre-audits to avoid duplicates
- [ ] Confirm this is not a `satisfactory` or `out-of-scope` finding from automated lists

---

## Manual Validation Checklist

### 1. Code Context Review
- [ ] **Open the source file** and navigate to Line {case_data.get('line', 'N/A')}
- [ ] **Read surrounding code** (20-30 lines before and after)
- [ ] **Identify the contract** this function belongs to
- [ ] **Check inheritance** - any parent contracts with related logic?
- [ ] **Review imports** - using vulnerable versions of libraries?

### 2. Access Control Analysis
- [ ] **What is the visibility?** (public/external/internal/private)
- [ ] **Required permissions?** Who can call this:
  - [ ] Anyone (external/public)
  - [ ] Only owner/admin
  - [ ] Only specific roles
  - [ ] Only other protocol contracts
- [ ] **Verified modifiers:**
  - [ ] `onlyOwner` / `onlyRole`
  - [ ] `nonReentrant`
  - [ ] `whenNotPaused`
  - [ ] Custom access control modifiers

### 3. Sensitive Operations Present
"""
    
    # Add sensitive operations
    for op_type, op_desc in sensitive_ops:
        checklist += f"- [ ] **{op_type.upper()}**: {op_desc}\n"
    
    checklist += f"""
### 4. Protection Mechanisms to Verify
"""
    
    for prot_type, prot_desc in protections:
        checklist += f"- [ ] **{prot_type}**: {prot_desc}\n"
    
    checklist += f"""
### 5. Impact Assessment
- [ ] **Can this lead to fund loss?** (direct or indirect)
- [ ] **What is the maximum impact?**
  - [ ] User funds stolen
  - [ ] Protocol funds drained
  - [ ] DoS (service disruption)
  - [ ] Griefing (harm but no profit)
  - [ ] Incorrect accounting (no immediate loss)
- [ ] **Attack cost vs benefit viable?**
- [ ] **Affected users:**
  - [ ] All users
  - [ ] Specific subset
  - [ ] Only protocol itself

### 6. False Positive Checks
- [ ] **Is the finding actually reachable?** (not a dead code path)
- [ ] **Is there existing mitigation?** (check called internally with validation)
- [ ] **Is this a test/mock contract?**
- [ ] **Is this finding already documented?** (check README, audit reports)
- [ ] **Similar patterns elsewhere?** (check if protocol uses same pattern safely)

### 7. Exploitability Reality Check
**Only answer YES if you can articulate the actual attack:**
- [ ] Can you describe step-by-step how an attacker would exploit this?
- [ ] Is there a realistic prerequisite for the attack?
- [ ] Would this be profitable for an attacker?
- [ ] Can you write a PoC demonstrating the issue?

---

## Likelihood Indicators

### ✅ Suggests Valid Finding
"""
    for indicator in indicators['likely_valid']:
        checklist += f"- {indicator}\n"
    if not indicators['likely_valid']:
        checklist += "- (No strong indicators - requires thorough validation)\n"
    
    checklist += f"""
### ⚠️ Suggests Unclear (Needs Deeper Investigation)
"""
    for indicator in indicators['unclear']:
        checklist += f"- {indicator}\n"
    if not indicators['unclear']:
        checklist += "- (Clear enough to judge)\n"
    
    checklist += f"""
### ❌ Suggests False Positive
"""
    for indicator in indicators['likely_false_positive']:
        checklist += f"- {indicator}\n"
    if not indicators['likely_false_positive']:
        checklist += "- (No obvious red flags)\n"
    
    checklist += f"""
---

## Final Judgment

**Select one:**

### Option A: likely_valid
"This finding appears to be a genuine vulnerability requiring bounty submission"

**Conditions met:**
- [ ] Clear attack vector identified
- [ ] Impact confirmed (fund loss or critical DoS)
- [ ] Not a false positive or duplicate
- [ ] PoC can be developed

**Next steps:**
1. Run `build_final_report_template.py` to generate submission template
2. Develop PoC code
3. Write detailed report with reproduction steps
4. Submit to appropriate platform

### Option B: unclear
"Require additional investigation before determination"

**Reasons:**
- [ ] Need to review more code context
- [ ] Impact assessment uncertain
- [ ] Require discussion with protocol team

**Next steps:**
1. Conduct deeper code review
2. Consult protocol documentation
3. Check similar findings in other protocols
4. Re-run validation in 24 hours

### Option C: likely_false_positive
"This finding appears to be invalid or not actionable"

**Reasons:**
- [ ] Finding not reachable in production
- [ ] Existing protection makes it safe
- [ ] Is test/mock code
- [ ] Similar to known acceptable patterns

**Next steps:**
1. Run `update_validation_result.py` to mark as `likely_false_positive`
2. Add notes explaining why
3. This will be tracked in noise registry

---

## Validation Notes

**Reviewer:** _________________  
**Date:** _________________  
**Time spent:** ___________ minutes  

**Initial assessment (before deep dive):** _______________

**Detailed observations:**

```
[Space for detailed notes]

1. Code review findings:

2. Attack vector analysis:

3. Impact assessment:

4. Comparison to similar findings:

5. Final judgment reasoning:
```

---
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*  
*Phase 16: Manual Validation Workflow*
"""
    
    return checklist


def build_score_reason(case):
    """Build explanation for why this case was scored highly"""
    reasons = []
    
    score = case.get('score', 0)
    protocol_type = case.get('protocol_type', 'unknown')
    protocol_risk = case.get('protocol_risk', 'medium')
    check = case.get('check', 'unknown')
    
    if protocol_risk == 'high':
        reasons.append(f"High-risk protocol type ({protocol_type})")
    if protocol_risk == 'medium':
        reasons.append(f"Medium-risk protocol type ({protocol_type})")
    
    if 'reentrancy' in check.lower():
        reasons.append("Reentrancy issues are typically critical")
    if 'unchecked' in check.lower():
        reasons.append("Unchecked transfers can lead to silent failures")
    if 'access' in check.lower():
        reasons.append("Access control failures can be severe")
    if 'oracle' in check.lower():
        reasons.append("Oracle manipulation affects protocol-wide pricing")
    if 'bridge' in check.lower():
        reasons.append("Bridge issues can cause cross-chain fund loss")
    
    base_score = case.get('base_score', score)
    if base_score > 500:
        reasons.append(f"High base slither score ({base_score})")
    
    reasons.append(f"Protocol weight multiplier: {case.get('protocol_weight', 1.0)}x")
    reasons.append(f"Check weight multiplier: {case.get('check_weight', 1.0)}x")
    
    return "\n".join([f"- {r}" for r in reasons])


def main():
    parser = argparse.ArgumentParser(
        description='Build validation checklist for high-score finding'
    )
    parser.add_argument('--project', required=True, help='Project name')
    parser.add_argument('--case-id', required=True, help='Case ID')
    parser.add_argument('--case-file', required=True, help='Path to case JSON file')
    
    args = parser.parse_args()
    
    # Load case
    case = load_case(args.case_file)
    
    # Build checklist
    checklist_content = build_checklist(args.project, args.case_id, case)
    
    # Ensure output directory exists
    os.makedirs(VALIDATION_DIR, exist_ok=True)
    
    # Write checklist
    output_path = Path(VALIDATION_DIR) / f"{args.project}_{args.case_id}_checklist.md"
    with open(output_path, 'w') as f:
        f.write(checklist_content)
    
    print(f"Generated validation checklist: {output_path}")
    
    # Print summary
    print(f"\nFinding: Line {case.get('line', 'N/A')} - {case.get('check', 'unknown')}")
    print(f"Score: {case.get('score', 0)}")
    print(f"Status: {case.get('status', 'unknown')}")
    print(f"\nNext steps:")
    print("1. Review the checklist systematically")
    print("2. Check off items as you validate")
    print("3. Make final judgment: likely_valid / unclear / likely_false_positive")
    print("4. Run update_validation_result.py to record findings")


if __name__ == '__main__':
    main()
