#!/usr/bin/env python3
"""
Submission Draft Builder
Phase 15 + 16: Generate structured bounty submission drafts from confirmed findings.
Updated for Phase 16: Added clear warnings and validation workflow integration.

DO NOT generate for observations - only needs_review/likely_valid findings should be drafted.
All drafts are marked as HYPOTHESIS and require manual validation.

SECURITY PRINCIPLES:
- No exploit automation
- No attack generation
- No bypass techniques
- Only authorized bounty research
"""

import os
import json
import re
from datetime import datetime
from pathlib import Path

def load_scoring_rules():
    """Load severity mapping from scoring rules."""
    rules_path = Path(__file__).parent.parent / "configs" / "scoring_rules.json"
    if rules_path.exists():
        with open(rules_path) as f:
            return json.load(f)
    return {}

def map_severity_to_standard(slither_severity, check_type, final_score):
    """
    Map Slither severity + final score to standard bounty severity.
    Higher final_score = more severe within the same category.
    """
    severity_map = {
        "High": {
            (2000, float('inf')): "H",
            (1000, 2000): "M",
        },
        "Medium": {
            (1000, float('inf')): "M",
            (500, 1000): "L",
        },
        "Low": "L",
        "Informational": "N/A"
    }
    
    if slither_severity in ["High"]:
        for (low, high), sev in severity_map["High"].items():
            if low <= final_score < high:
                return sev
        return "H"
    elif slither_severity in ["Medium"]:
        for (low, high), sev in severity_map["Medium"].items():
            if low <= final_score < high:
                return sev
        return "M"
    elif slither_severity in ["Low"]:
        return "L"
    else:
        return "N/A"

def determine_confidence_level(check_type, file_path, has_manual_notes=False):
    """Determine confidence based on check type, file location, and manual notes."""
    confidence = "Medium"
    
    high_confidence_checks = [
        "reentrancy", "unchecked-transfer", "arbitrary-send",
        "access-control", "delegatecall", "selfdestruct"
    ]
    
    if any(check in check_type.lower() for check in high_confidence_checks):
        confidence = "High"
    
    core_patterns = ["/Vault", "/Pool", "/Bridge", "/Router", "/Core"]
    if any(pattern in file_path for pattern in core_patterns):
        confidence = "High" if confidence == "High" else "Medium-High"
    
    if has_manual_notes:
        confidence = "High" if confidence.startswith("High") else "Medium-High"
    
    return confidence

def generate_validation_angles(check_type, file_path, function_name=None):
    """
    Phase 16: Generate neutral validation angles to inspect.
    Replaces attack path hypothesis with inspection-focused guidance.
    """
    
    angles = {
        "reentrancy": f"""
**Potential Validation Angles to Inspect**:

1. **External Call Pattern**
   - Inspect where external calls are made in {function_name or 'this function'}
   - Check if state changes happen before or after external calls
   - Verify if recipient addresses are user-controlled or protocol-controlled

2. **Reentrancy Protection Verification**
   - Look for nonReentrant modifier or similar mutex patterns
   - Check if CEI (Checks-Effects-Interactions) pattern is followed
   - Inspect if there are any nested external calls

3. **State Consistency**
   - Verify critical state variables are updated appropriately
   - Check if balance/accounting updates happen before external calls
   - Inspect for any potential double-counting scenarios

**Key Questions to Answer**:
- Is the external call to a trusted protocol contract or user-provided address?
- Are state variables that affect fund calculations updated before external calls?
- Does the function follow the CEI pattern consistently?""",
        
        "unchecked-transfer": f"""
**Potential Validation Angles to Inspect**:

1. **Return Value Handling**
   - Inspect token.transfer() / transferFrom() calls in {function_name or 'this function'}
   - Check if return values are checked or ignored
   - Verify which token standards are involved (ERC20, ERC777, etc.)

2. **Token Behavior Analysis**
   - Check if the tokens involved can return false instead of reverting
   - Inspect if there are any non-standard token implementations
   - Verify how the protocol handles failed transfers

3. **Accounting Impact**
   - Check if internal accounting is updated regardless of transfer success
   - Inspect for potential state inconsistencies
   - Verify if there are subsequent operations that depend on transfer success

**Key Questions to Answer**:
- Does the token return false on failure or revert?
- Are internal state updates coupled with external transfer success?
- Could failed transfers lead to accounting inconsistencies?""",
        
        "access-control": f"""
**Potential Validation Angles to Inspect**:

1. **Permission Verification**
   - Inspect who can call {function_name or 'this function'}
   - Check for missing onlyOwner, onlyRole, or similar modifiers
   - Verify if msg.sender validation exists and is correct

2. **Privileged Operations**
   - Check if the function performs operations affecting user funds
   - Inspect if it modifies critical protocol parameters
   - Verify if it can be used to drain protocol or user assets

3. **Bypass Possibilities**
   - Check for any indirect ways to call privileged functions
   - Inspect inheritance and override patterns
   - Verify if there are any initialization vulnerabilities

**Key Questions to Answer**:
- Should this function be callable by anyone or only authorized roles?
- Does the function affect user funds or critical protocol state?
- Are there any ways to bypass the intended access control?""",

        "default": f"""
**Potential Validation Angles to Inspect**:

1. **Pattern Context Analysis**
   - Inspect the specific context of the {check_type} finding
   - Check Slither documentation for this detector type
   - Verify if the pattern applies to your specific protocol context

2. **Business Logic Validation**
   - Check if the detected pattern is intentional (design choice)
   - Inspect if there are mitigating factors in the code
   - Verify impact in the context of this specific protocol

3. **Comparison Analysis**
   - Look for similar patterns in related functions
   - Check if other parts of the codebase handle this differently
   - Inspect previous audit reports for similar findings

**Key Questions to Answer**:
- Is this pattern actually problematic in this specific context?
- Are there existing protections or validations that mitigate the issue?
- Would fixing this improve security, or is it a design trade-off?"""
    }
    
    for key, template in angles.items():
        if key in check_type.lower():
            return template
    
    return angles["default"]

def generate_suggested_fix(check_type, file_path):
    """Generate suggested fix direction based on finding type."""
    
    fixes = {
        "reentrancy": """
**Suggested Fix Direction**:
1. Implement checks-effects-interactions pattern
2. Consider ReentrancyGuard (OpenZeppelin) for non-critical paths
3. Use pull-over-push for external calls
4. Document why each external call is safe (if false positive)

**Reference**: https://consensys.github.io/smart-contract-best-practices/attacks/reentrancy/""",
        
        "unchecked-transfer": """
**Suggested Fix Direction**:
1. Use SafeERC20 from OpenZeppelin which handles non-standard tokens
2. Or explicitly check return value: `require(token.transfer(...), "Transfer failed")`
3. Consider using ERC20 with revert-on-failure behavior if possible

**Reference**: https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/contracts/token/ERC20/utils/SafeERC20.sol""",
        
        "access-control": """
**Suggested Fix Direction**:
1. Add onlyOwner or role-based modifier (AccessControl from OpenZeppelin)
2. Set access control in constructor with immutable owner
3. Consider timelock for critical operations
4. Verify modifier is applied consistently across all privileged functions

**Reference**: https://docs.openzeppelin.com/contracts/4.x/access-control""",

        "default": """
**Suggested Fix Direction**:
1. Review Slither wiki for this specific check
2. Apply standard remediation for this pattern
3. Verify fix does not break existing functionality
4. Add regression tests

**Reference**: https://github.com/crytic/slither/wiki/Detector-Documentation"""
    }
    
    for key, fix in fixes.items():
        if key in check_type.lower():
            return fix
    
    return fixes["default"]

def get_validation_status_warning(status, validation_status):
    """
    Phase 16: Generate appropriate warning based on case status.
    Returns warning text if case is not suitable for drafting.
    """
    
    # Check validation_status first (Phase 16 workflow)
    if validation_status in ['likely_false_positive', 'duplicate', 'out_of_scope']:
        return f"""
╔════════════════════════════════════════════════════════════════╗
║  ⚠️  VALIDATION STATUS: {validation_status.upper()}                    ║
╠════════════════════════════════════════════════════════════════╣
║  This case has been marked as {validation_status}.                    ║
║  It is NOT recommended to proceed with bounty submission.      ║
║                                                                ║
║  Recommended actions:                                          ║
""" + ("║  • Review validation notes in the case file                   ║\n" if validation_status == 'likely_false_positive' else "║  • Check for duplicates before proceeding                       ║\n" if validation_status == 'duplicate' else "║  • Verify scope documentation                                   ║\n") + """╚════════════════════════════════════════════════════════════════╝
"""
    
    # Check original finding_status
    if status == "observation":
        return """
╔════════════════════════════════════════════════════════════════╗
║  🚫 WARNING: OBSERVATION LEVEL FINDING                         ║
╠════════════════════════════════════════════════════════════════╣
║  This case is marked as 'observation' - a low-confidence       ║
║  finding that requires significant manual review.              ║
║                                                                ║
║  BEFORE proceeding:                                            ║
║  1. Complete validation checklist                              ║
║  2. Run: build_validation_checklist.py                         ║
║  3. Update status to 'likely_valid' if confirmed               ║
║                                                                ║
║  Do NOT submit this finding without thorough validation.       ║
╚════════════════════════════════════════════════════════════════╝
"""
    
    if status not in ["needs_review", "likely_valid"]:
        return f"""
╔════════════════════════════════════════════════════════════════╗
║  ⚠️  STATUS WARNING: {status.upper()}                              ║
╠════════════════════════════════════════════════════════════════╣
║  This case status is '{status}'.                               ║
║  Recommended for bounty submission: needs_review or likely_valid║
║                                                                ║
║  Current status may indicate:                                  ║
║  • Incomplete triage                                           ║
║  • Pending validation                                          ║
║  • Low priority finding                                        ║
╚════════════════════════════════════════════════════════════════╝
"""
    
    return None

def build_submission_draft(project, case_id, notes=""):
    """
    Build a submission draft from a triage case.
    Phase 16: Enhanced with validation workflow warnings.
    """
    # Load case file
    case_path = Path(__file__).parent.parent / "data" / "triage" / f"{project}_cases.json"
    
    if not case_path.exists():
        print(f"❌ Case file not found: {case_path}")
        return None
    
    with open(case_path) as f:
        cases = json.load(f)
    
    # Find specific case
    target_case = None
    for case in cases:
        if case.get("case_id") == case_id:
            target_case = case
            break
    
    if not target_case:
        print(f"❌ Case {case_id} not found")
        return None
    
    # Check status and validation_status
    finding_status = target_case.get("finding_status", "unknown")
    validation_status = target_case.get("validation_status", "pending")
    
    # Get warning if applicable
    status_warning = get_validation_status_warning(finding_status, validation_status)
    show_big_warning = status_warning is not None
    
    # Extract fields
    title = target_case.get("title", "Untitled Finding")
    desc = target_case.get("description", "No description")
    file = target_case.get("file", "unknown")
    line = target_case.get("line", "unknown")
    check = target_case.get("check", "unknown")
    severity = target_case.get("severity", "unknown")
    final_score = target_case.get("score", 0)
    score_breakdown = target_case.get("score_breakdown", {})
    protocol_type = score_breakdown.get("protocol_type", "unknown")
    affected_functions = target_case.get("affected_functions", [])
    
    # Map to bounty severity
    bounty_severity = map_severity_to_standard(severity, check, final_score)
    
    # Determine confidence
    has_notes = bool(notes and notes.strip())
    confidence = determine_confidence_level(check, file, has_notes)
    
    # Generate validation angles (Phase 16 - replaces attack path)
    function_name = affected_functions[0] if affected_functions else None
    validation_angles = generate_validation_angles(check, file, function_name)
    fix_direction = generate_suggested_fix(check, file)
    
    # Build template
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    draft = f"""# Bounty Submission Draft

{status_warning if show_big_warning else ''}

# DRAFT FOR HUMAN REVIEW ONLY
# DO NOT SUBMIT WITHOUT COMPLETING VALIDATION CHECKLIST
# Phase 16: Manual Validation Required

---

**⚠️ IMPORTANT: THIS IS A DRAFT FOR MANUAL VALIDATION ⚠️**

**Status**: {'⚠️ VALIDATION REQUIRED' if show_big_warning else '✅ NEEDS_REVIEW - Ready for validation'}
**Finding Status**: {finding_status}
**Validation Status**: {validation_status}
**Generated**: {timestamp}
**Case ID**: {case_id}
**Tool**: Kimi Claw Bounty Hunter v1.0 (Phase 16)

---

## Executive Summary

**Project**: {project}  
**Finding Title**: {title}  
**Severity (Draft)**: {bounty_severity} (Confidence: {confidence})

{'**⚠️ WARNING**: ' + ('Observation level - requires extensive validation' if finding_status == 'observation' else 'Validation status indicates this may not be actionable' if validation_status in ['likely_false_positive', 'duplicate', 'out_of_scope'] else 'Status requires attention') if show_big_warning else '**Status**: Ready for validation workflow'}

### Why This Matters

[PROTOCOL_CONTEXT: {protocol_type.upper()}]

{desc}

**Key Risk**: {target_case.get("key_risk", "Requires manual assessment")}

---

## Technical Details

### Affected Components
- **File**: `{file}`
- **Line**: `{line}`
- **Check Type**: `{check}`
- **Affected Functions**: {', '.join(affected_functions) if affected_functions else 'To be determined'}

### Scoring Context
```
Base Score: {score_breakdown.get('base_score', 'N/A')}
Protocol Weight: {score_breakdown.get('protocol_weight', 'N/A')} ({protocol_type})
Check Weight: {score_breakdown.get('check_weight', 'N/A')}
File Weight: {score_breakdown.get('file_weight', 'N/A')}
Final Score: {final_score}
```

**Interpretation**: Higher protocol weight ({score_breakdown.get('protocol_weight', 'N/A')}x) indicates this is in a {'high-risk' if score_breakdown.get('protocol_weight', 1) >= 1.3 else 'standard'} contract area.

---

## Root Cause Hypothesis

**Automated Analysis**:
The finding indicates a `{check}` pattern in `{file}`.

**Hypothesis**:
This pattern suggests potential {check.replace('-', ' ')} vulnerability in the {protocol_type} context.

**Why This Check Fired**:
- Slither detected {check} through static analysis
- Pattern matched: [Refer to Slither detector docs]
- Context: {protocol_type} protocol with {severity} severity baseline

**Manual Validation Required**:
- [ ] Confirm this is actual vulnerability, not false positive
- [ ] Verify pattern exists in current codebase version
- [ ] Assess if exploit path is practically achievable
- [ ] Calculate actual impact (not theoretical)

---

## Validation Inspection Guide

{validation_angles}

---

## Evidence Collected

### From Static Analysis
```json
{json.dumps(target_case, indent=2)}
```

### Manual Notes
{notes if notes else "_No manual notes provided. Add your observations here._"}

### Required Additional Evidence
- [ ] Validation checklist completed (run build_validation_checklist.py)
- [ ] Proof of Concept (PoC) contract (if applicable)
- [ ] Impact calculation (funds at risk)
- [ ] Similar findings in audit reports researched

---

## Required Validation

### Phase 16 Validation Workflow

**Step 1: Generate Validation Checklist**
```bash
python3 scripts/build_validation_checklist.py \\
    --project {project} \\
    --case-id {case_id} \\
    --case-file data/cases/case_{project}_{case_id}.json
```

**Step 2: Complete Manual Review**
- [ ] Review all checklist items
- [ ] Document findings in notes
- [ ] Make preliminary judgment

**Step 3: Update Validation Status**
```bash
# If confirmed valid:
python3 scripts/update_validation_result.py \\
    --project {project} \\
    --case-id {case_id} \\
    --status likely_valid \\
    --notes "Validation completed: [your findings]"

# If false positive:
python3 scripts/update_validation_result.py \\
    --project {project} \\
    --case-id {case_id} \\
    --status likely_false_positive \\
    --notes "False positive because: [reason]"
```

**Step 4: Generate Final Report (only if likely_valid)**
```bash
python3 scripts/build_final_report_template.py \\
    --project {project} \\
    --case-id {case_id} \\
    --cases-file data/triage/{project}_cases.json
```

---

## Suggested Fix Direction

{fix_direction}

---

## Open Questions

1. **Is this a false positive?** Consider:
   - Is the external call to a trusted contract?
   - Are there existing reentrancy guards?
   - Is the state update order correct?

2. **What is the actual impact?**
   - Can this be exploited with current contract state?
   - What is the minimum attacker investment?
   - Are there any prerequisite conditions?

3. **Has this been reported before?**
   - Search Sherlock/Code4rena/Immunefi for: {project} {check}
   - Check previous audit reports
   - Review GitHub issues/PRs

4. **Why did automated scoring rank this?**
   - Protocol type: {protocol_type} (weight: {score_breakdown.get('protocol_weight', 'N/A')})
   - File path: {file.split('/')[-1] if '/' in file else file}
   - Check type: {check} (weight: {score_breakdown.get('check_weight', 'N/A')})

---

## Submission Readiness

**Current State**: {'🚫 NOT READY - Requires validation workflow completion' if show_big_warning else '⚠️ VALIDATION REQUIRED - Complete checklist first'}

**Recommended Action**: 
{'Complete Phase 16 validation workflow before proceeding.' if show_big_warning else 'Complete validation checklist, then update status to likely_valid.'}

**Validation Requirements**:
- [ ] Checklist generated and reviewed
- [ ] Manual code inspection completed
- [ ] Validation status updated
- [ ] Final report generated (if likely_valid)

**Estimated Time to Quality Submission**: 4-8 hours
- Validation checklist: 1-2 hours
- PoC development: 2-4 hours
- Write-up refinement: 1-2 hours

---

*Draft generated by Kimi Claw Bounty Hunter (Phase 16)*  
*This is an automated assistant - human validation is required*  
*Do not submit without completing validation workflow*
"""
    
    # Write draft
    output_dir = Path(__file__).parent.parent / "data" / "submissions"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = output_dir / f"{project}_{case_id}_draft.md"
    
    with open(output_path, 'w') as f:
        f.write(draft)
    
    print(f"✅ Draft generated: {output_path}")
    print(f"   Finding Status: {finding_status}")
    print(f"   Validation Status: {validation_status}")
    print(f"   Severity (Draft): {bounty_severity}")
    print(f"   Confidence: {confidence}")
    
    if show_big_warning:
        print()
        print("🚫 IMPORTANT: This draft has status warnings.")
        print("   Complete Phase 16 validation workflow before considering submission.")
    else:
        print()
        print("⚠️  Complete validation checklist before submitting.")
    
    return output_path

def main():
    """CLI entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Build bounty submission draft from case (Phase 16)'
    )
    parser.add_argument('--project', required=True, help='Project name')
    parser.add_argument('--case-id', required=True, help='Case ID (e.g., synthetix_001)')
    parser.add_argument('--notes', default='', help='Additional manual notes')
    
    args = parser.parse_args()
    
    draft_path = build_submission_draft(args.project, args.case_id, args.notes)
    
    if draft_path:
        print(f"\n📄 Open with: cat {draft_path}")
        print(f"📝 Next: Run build_validation_checklist.py to start validation")

if __name__ == "__main__":
    main()
