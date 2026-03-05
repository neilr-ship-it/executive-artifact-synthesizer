# Golden Dataset Annotations
## Project 2: Internal Insights Tool Pilot

All artifacts are from the same Microsoft CE&S project, covering February 2026 activities.

---

## Test Case 1: Field Feedback Summary

### Input Artifact
**File:** `P2_Field_Feedback_Summary.pdf`

**Ground Truth Metadata:**
- **Project:** Project 2: Internal Insights Tool Pilot
- **Team:** CE&S / Internal Tools
- **Owner:** David K., Senior UX Researcher
- **Date/Period:** February 18, 2026
- **Artifact Type:** Field Feedback Summary / User Research Report

### Expected 3x3 Output (Ground Truth)
**Source:** `P2_Field_Feedback_Summary_GroundTruth.pdf`

**Wins:**
1. Completed Usability Sessions - 25 sessions across NA, EMEA, APAC identified friction & satisfaction areas
2. Reduced MBR Prep Time - Customer-level navigation praised, will reduce MBR preparation time
3. Reduced Cognitive Load UI - Clean, data-forward hierarchy eliminates toggling between Power BI reports

**Upcoming:**
1. Customizable Threshold Alerts - Build automated email/Teams notifications for consumption drops
2. Automate CRM Tagging - Prioritize CRM integration to replace manual data entry
3. Data Validation UI Indicators - Implement clear indicator separating real-time vs finance-validated data

**Risks:**
1. Data Trust Gap - Discrepancies between live telemetry and finance-validated reports impact field confidence
2. AI Workload Granularity - Users struggle to differentiate overlapping AI categories (Copilot vs Azure OpenAI)
3. Initiative Tagging Overhead - Manual process prone to human error, adds administrative overhead

---

## Test Case 2: Weekly Status Report

### Input Artifact
**File:** `P2_Weekly_Status_Report_docx.pdf`

**Ground Truth Metadata:**
- **Project:** Project 2: Internal Insights Tool Pilot
- **Team:** CE&S
- **Owner:** Mike R., Business Program Manager
- **Date/Period:** February 16-20, 2026
- **Artifact Type:** Weekly Status Report

### Expected 3x3 Output (Ground Truth)
**Source:** `P2_Weekly_Status_Report_GroundTruth.pdf`

**Wins:**
1. Foundational Data Layer Established - Data engineering finalized initial integration for Azure metrics without disrupting finance processes
2. UX Aligned with Field Needs - V2 wireframes delivered, incorporating customer-level trend views
3. Early Efficiency Gains - 18% reduction in reporting prep time, tracking toward 30% target

**Upcoming:**
1. Finalize Metric Definitions - Lock final MVP metric definitions (Target: Feb 25)
2. Determine Refresh Cadence Strategy - Secure leadership decision on decoupling daily operational vs weekly validated views (Target: Feb 27)
3. Establish SLAs - Formalize Finance Data Refresh SLA for data latency (Target: Mar 6)

**Risks:**
1. Data Fragmentation - Inconsistent Copilot telemetry preventing automated tracking, delaying pipeline
2. Data Trust Degradation - Lag between live engineering telemetry and finance-validated reports causing confusion
3. Compliance Blockers - Pending legal/governance approvals prohibit expanding pilot to EMEA/APAC

---

## Test Case 3: Quarterly Business Review

### Input Artifact
**File:** `QBR_P2_Interrnal_Insights_Tool_Pilot_pptx.pdf`

**Ground Truth Metadata:**
- **Project:** Project 2: Internal Insights Tool Pilot
- **Team:** CE&S GCS
- **Owner:** Mike R., Business Program Manager
- **Date/Period:** FY26 Q3 (February 2026)
- **Artifact Type:** Quarterly Business Review Presentation

### Expected 3x3 Output (Ground Truth)
**Source:** `P2_QBR_Presentation_GroundTruth.pdf`

**Wins:**
1. MVP Successfully Deployed to Pilot Cohort - V1 MVP deployed to NA cohort, onboarded 25 CE&S field leads
2. Foundational Data Layer Established - Core Azure metrics centralized without disrupting finance pipelines
3. Strong Early Adoption and Engagement - 92% weekly active usage rate, 4.5 sessions/week/user
4. Operational Efficiency Improvements - 18% reduction in reporting prep time
5. Stable Execution and Budget Controls - Within OpEx budget, no support escalation tickets

**Upcoming:**
1. Finalize Standardized AI Metric Definitions - Unified standard for tracking Copilot seat activations
2. Leadership Decision on Global Rollout - Present Q3 findings to CE&S leadership for budget authorization
3. Release V2 Dashboard with Automated Tagging - Integrate automated CRM tagging
4. Resolve Refresh Cadence Strategy - Decide on daily operational vs weekly validated views
5. Complete AI Telemetry Alignment - Resolve competing Copilot data structures

**Risks:**
1. AI Telemetry Inconsistencies - Differences in tracking prevent automated dashboard refreshes
2. Data Reconciliation Lag - Finance-validated reports lag behind engineering telemetry
3. Pending GDPR Approvals Blocking Expansion - Prevents deployment to EMEA/APAC teams
4. Manual Initiative Tagging Friction - Major friction point reported by field participants
5. Delayed AI Telemetry Alignment Milestone - Pending due to competing data structures

---

## Cross-Document Test Case

### Multi-Document Synthesis
**Input:** All 3 artifacts uploaded together
**Filters:** Project = "Project 2", Team = "CE&S", Period = "February 2026"

### Expected Aggregated 3x3 (Synthesized from all 3 docs)

**Wins (Consolidated):**
1. Foundational Data Layer Established (mentioned in all 3 docs)
2. Strong Early Adoption - 92% usage rate, 18% efficiency gains
3. UX Aligned with Field Needs - V2 wireframes delivered

**Upcoming (Consolidated):**
1. Finalize Metric Definitions (Feb 25 target)
2. Determine Refresh Cadence Strategy (Feb 27 target)
3. Automate CRM Tagging / Release V2

**Risks (Consolidated):**
1. Data Fragmentation / AI Telemetry Inconsistencies (critical across all docs)
2. Data Trust Degradation / Reconciliation Lag (medium impact)
3. Compliance Blockers / GDPR Approvals (blocking expansion)

---

## Evaluation Criteria

### Metadata Extraction Accuracy
- Did AI correctly identify "Project 2: Internal Insights Tool Pilot"?
- Did AI extract correct team (CE&S, Internal Tools, CE&S GCS)?
- Did AI identify correct date/period (February 2026, specific dates)?
- Did AI recognize correct owners (Mike R., David K.)?

### Single-Document 3x3 Quality
- Are wins/risks/upcoming items accurately extracted?
- Is the summary faithful to source document?
- Are key details preserved (percentages, dates, names)?

### Multi-Document Synthesis Quality
- Does the system retrieve relevant chunks from all 3 documents?
- Does the synthesized summary avoid duplication?
- Are overlapping themes consolidated appropriately?
- Is attribution maintained (which doc said what)?

---

## Notes

- All 3 documents reference the same recurring themes:
  - Data trust/reconciliation lag
  - Copilot telemetry inconsistencies  
  - 18% efficiency improvement
  - GDPR/compliance blockers
  
- This redundancy is intentional - tests the system's ability to deduplicate and synthesize

- Week/date variations test flexible date extraction:
  - "February 18, 2026" (specific date)
  - "February 16-20, 2026" (date range)
  - "FY26 Q3 (February 2026)" (fiscal period)