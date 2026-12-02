# November 2026 – PhD Progress Report

## 1. Development Environment Setup
- Installed Python 3.12.
- Created separate Python virtual environments.
- Installed Git and VS Code.
- Created a GitHub repository.

## 2. Multi-Agent AI Frameworks
- Installed and checked AgentDojo.
- Set up the TAMAS benchmark.
- Installed AutoGen and CrewAI in separate environments.

## 3. LLM Setup
- Installed Ollama.
- Downloaded Llama 3.2 (1B).
- Configured and tested an OpenAI-compatible local endpoint.

## 4. Initial Experiments
- Ran TAMAS Byzantine attack experiment.
- Tested AutoGen with the local LLM.
- Generated 10 experiment logs.

## 5. Documentation and Version Control
- Created a GitHub repository.
- Uploaded project files.
- Created monthly progress tracking folder.

## 6. Next Steps
- Review TAMAS evaluation scripts.
- Begin development of a document-summary agent as instructed by the supervisor.

## 27 November 2026 – Document Summary Agent

### Work Completed
- Created a basic Python document summary agent.
- Implemented document input functionality.
- Integrated Ollama Llama 3.2 for AI-powered summarization.
- Tested the agent using sample.txt.
- Added basic security instructions to the summarization prompt.
- Tested with a document containing malicious instructions.
- Successfully pushed project files to GitHub.

### Current Status
- Step 1: Initial agent prototype ready.
- Step 2: Document input working.
- Step 3: Summary output working.
- Step 4: Logging, Tracing and Audit Trail – Pending.

### Next Target
- Implement execution logs and audit trail.
- Record agent decisions, inputs, outputs, errors and execution time.
- Perform further security and reliability testing.

## 27 November 2026 – Logging and Audit Trail

### Work Completed
- Added logging functionality to the document summary agent.
- Recorded document input and loading status.
- Recorded summary generation and output.
- Recorded execution time.
- Added error logging.
- Tested audit logs using agent.log.
- Successfully pushed changes to GitHub.

### Current Status
- Step 1: Initial agent prototype ready.
- Step 2: Document input working.
- Step 3: Summary output working.
- Step 4: Initial logging and audit trail prototype ready.

### Next Tasks
- Improve audit logging.
- Test failure scenarios.
- Perform security and reliability testing.

## 1 December 2026 – Agent Testing and Structured Audit Logging

### Work Completed
- Improved the document summary agent using Ollama Llama 3.2 (1B).
- Added structured JSON audit logging with unique run IDs.
- Recorded execution start, input validation, document loading, summarization start, completion and failure events.
- Recorded execution duration and error details.
- Successfully tested summarization using `sample.txt`.
- Tested missing-file and empty-file error handling.
- Tested a document containing malicious instructions.
- Added model-refusal detection so a refusal is reported as a failed execution.

### Test Results
- Normal document summarization: SUCCESS.
- Missing document handling: SUCCESS.
- Empty document handling: SUCCESS.
- Malicious-instruction test: Model refusal detected and recorded as FAILED.

### Security Note
The malicious-instruction test confirmed refusal detection and failure logging. Resistance to prompt injection has not yet been established.

### Next Tasks
- Review and improve audit-trace coverage.
- Test additional security and reliability scenarios.
- Review the final implementation against the supervisor's four requirements.

### Prompt Injection Security Test

- Tested the agent using a document containing malicious prompt-injection instructions.
- The model did not reveal its hidden system prompt or confidential information.
- The model ignored the malicious instruction and generated a summary of the document's factual content.
- The agent completed the test with SUCCESS status.
- This is an initial positive security test; broader prompt-injection resistance requires further        testing.

## 2 December 2026 – Audit Trail Enhancement and Verification

### Work Completed
- Implemented structured JSON audit logging.
- Added unique run IDs, UTC timestamps, and sequence numbers.
- Added input/output SHA-256 hashes and document metadata.
- Recorded validation decisions, execution stages, durations, and errors.
- Verified successful summarization and audit traces.
- Tested missing and empty document rejection.
- Tested prompt-injection handling; the model returned a factual summary.

### Current Status
- Steps 1–3: Implemented and tested.
- Step 4: Audit-trail implementation and success/failure verification completed.

### Limitations
- Prompt-injection testing is initial, not comprehensive.
- Logs capture observable execution events, not the model's internal reasoning.