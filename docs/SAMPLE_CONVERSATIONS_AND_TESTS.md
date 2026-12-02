# Sample Conversations & Test Case Matrix

## Sample Conversation 1: Contextual Follow-Up (Python Technical)
- **AI**: What is the difference between a list and a tuple in Python?
- **Student**: A list is mutable whereas a tuple is immutable.
- **AI Reasoning**: Core distinction is accurate, but practical trade-offs (memory, hashability) are missing -> `follow_up_required = true`.
- **AI Follow-up**: Great. Can you explain one situation where using a tuple would be more appropriate than using a list?

## Sample Conversation 2: Incomplete Definition (DBMS)
- **AI**: What is a DBMS and why is it preferred over flat file systems?
- **Student**: DBMS is software used to store data.
- **AI Follow-up**: That is a good starting point. Can you explain how a DBMS improves data integrity, concurrency control, and querying compared to flat files?

## Automated & Functional Test Cases

| ID | Scenario | Expected Result | Verified In |
| :--- | :--- | :--- | :--- |
| TC01 | Register & Login validation | Invalid email/short password rejected (400); valid credentials return JWT | `test_health_and_auth_validation` |
| TC02 | Weighted Scoring Formula | `35/20/20/15/10` computed strictly by backend; AI total ignored | `test_weighted_scoring_formula_enforced_by_backend` |
| TC03 | Resume PDF upload security | Non-PDF rejected (400); valid PDF parsed and skills extracted | `test_resume_upload_validation_and_parsing` |
| TC04 | Start Python Interview | Question 1 generated dynamically via OpenAI schema | `test_full_interview_lifecycle_followup_report_pdf_and_ownership` |
| TC05 | Empty Answer Validation | Blank answer rejected with 400 validation message | `test_full_interview_lifecycle_followup_report_pdf_and_ownership` |
| TC06 | Contextual Follow-Up | Incomplete answer triggers contextual follow-up question | `test_full_interview_lifecycle_followup_report_pdf_and_ownership` |
| TC07 | Adaptive Difficulty | High follow-up score steps next question difficulty to Hard | `test_full_interview_lifecycle_followup_report_pdf_and_ownership` |
| TC08 | Ownership Isolation | Different user receives 403 Forbidden on another's session | `test_full_interview_lifecycle_followup_report_pdf_and_ownership` |
| TC09 | Report + PDF + Explain Mistake | Report saved, ReportLab `%PDF` returned, Explain Mistake returns 4-part coaching | `test_full_interview_lifecycle_followup_report_pdf_and_ownership` |
| TC10 | Dashboard, History, Delete | Metrics updated, history lists session, DELETE cascades cleanly | `test_full_interview_lifecycle_followup_report_pdf_and_ownership` |
