# Use of AI

## Usage Log
- Understanding the concept of a event model, previously unfamiliar to the development team 
- Obtaining the hardware and feature specification of the reference hardware
- Reviewing the decision log for inconsistencies and gaps in logic.
- Drafting the state machine mermaid diagram from a description
- Reviewing the state machine diagram and the hardware description for inconsistencies and gaps in logic
- Draft log schema based on state machine
- Draft example log files from log schema 
- Review log files against event model
- Use previously-generated review guidance based on Google's technical writing, Python style guide, Robert Martin's Clean Code, and test-driven development principles. This is collected in /review-guidance.
- Draft Python-based CLI using development principles in review-guidance  
- Architecture changes for CLI tool
    - separate validation modules into sub-directory
    - move nominal hardware range to single file (limits.toml)
    - describe hardware checks performed in words
    - split tests into sub-directories for unit, integration, e2e
- Draft developer guidance section for README

