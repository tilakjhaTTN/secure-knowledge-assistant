\# Demo API Keys



These keys are hardcoded in `src/config.py` for demonstration only. In production, keys would be stored hashed in a database and rotated periodically. They are not real secrets — they authorise only read access to the 12 sample documents in this repository.



| Key | Team | Access |

|-----|------|--------|

| `hr_key_demo_001` | hr | HR docs (Leave Policy, Salary Bands, Disciplinary Process) + all 5 all-team docs |

| `finance_key_demo_001` | finance | Finance docs (Expense Policy, Budget Approval, Audit Checklist) + all 5 all-team docs |

| `general_key_demo_001` | general | Only the 5 all-team docs (Code of Conduct, IT Security Handbook, Office Hours, Incident Runbook, Employee Handbook) |



\## How to use



\### Swagger UI



Open \*\*http://localhost:8000/docs\*\* → `POST /ask` → \*\*Try it out\*\* → set \*\*X-API-Key\*\* and \*\*Request body\*\* → \*\*Execute\*\*.



\### curl



```bash

curl -X POST http://localhost:8000/ask \\

&#x20; -H "Content-Type: application/json" \\

&#x20; -H "X-API-Key: hr\_key\_demo\_001" \\

&#x20; -d '{"question":"How many days of annual leave do employees get?"}'

