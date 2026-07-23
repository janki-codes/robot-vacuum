# Robot Vacuum Event Log Inspector

## Task

In this task, you will define an event model for a robot vacuum, create example event log files using that model, and build a local tool that helps a specific user understand or investigate those logs.

## Requirements

Your solution should:

- Define and document an event model for a robot vacuum.
- Include at least two example event logs using this model:
  - One valid log representing a typical event sequence.
  - One imperfect log showing how your tool handles a non-ideal case, such as missing, conflicting, duplicated, incomplete, unknown, or unexpected events.
- Include a local inspection tool that ingests logs using your event model and derives useful interpretations from them.

### Event Model
Your event model does not need to be exhaustive, but it should be detailed enough that a reader can create additional logs without reading your source code. The focus should be on describing the boundary between robot vacuum subsystems: which subsystems exist, which events they emit, how events are represented, and how users or tools interpret them.

Depending on your use case, relevant details may include:

- The event log format, such as JSONL, YAML, CSV, or another local file format.
- The common event schema, including fields such as timestamp, event type, source, event ID, session ID, and payload.
- Supported event types and the subsystem or component that emits each type.
- Required and optional fields for each event type.
- Any assumptions, for example about ordering, event ID generation, or confidence values.
- What makes an event valid or invalid.

### Inspection Tool

Your local inspection tool should target a specific kind of user, such as a homeowner, developer, or support engineer. It should help that user make sense of the event logs by surfacing useful insights or simplifying their interpretation, rather than acting as a generic log viewer or filtering tool.

You may use any local interface that fits your solution, such as a CLI, terminal UI, web view, or desktop app.

You may wish to consider how the event model supports the inspection use case you choose.

## Implementation Constraints

- Do not use external services or APIs in the submitted tool. It should run locally from the included source code and example logs.
- You do not need to implement, simulate, or mock the upstream systems that generate events.
- There are no restrictions on programming language, libraries, or frameworks as long as it can be easily built and run, but be prepared to justify your choices.
- Please limit your work to 2-3 hours. Focus on a constrained event model and event sequences with an inspection workflow that is clear and helpful to the intended user.
- Use of AI tools is allowed. If you use them while developing your solution, please mention that in your documentation. The submitted work should still reflect your own understanding, and you should be able to explain the code, design choices, trade-offs, and limitations in a follow-up discussion without AI assistance.
- Ensure the solution runs on at least one major OS: Windows, macOS, or Ubuntu Linux. Document any platform-specific requirements or limitations.

## Submission Requirements

Please include:

- Source code for the local inspection tool.
- Example event logs using your documented event model.
- A README.md or separate documentation explaining:
  - The intended user and inspection use case.
  - How to build and run the tool.
  - Example commands for inspecting each included log.
  - The event model and log format.
  - Design decisions, assumptions, and trade-offs.
  - What you would improve with more time.
  - Any AI or LLM tools used while developing the solution, if applicable.

## Evaluation Criteria

- Event model clarity and subsystem boundary design.
- User experience and usefulness of the inspection output.
- Handling of incomplete, unexpected, duplicated, conflicting, or inconsistent event sequences.
- Code quality, structure, and reliability for the documented examples.
- Documentation clarity.
- Discussion of trade-offs, assumptions, and future improvements.