---
name: architecture-design
description: Design components, data flow, interfaces, diagrams, and technical decisions
---

# Architecture Design

Use this skill to turn approved requirements into an implementable design.

## Purpose

Create the minimum architecture that satisfies approved requirements.

## When to Use

Use after requirements and clarifications are approved.

## Required Inputs

- `docs/requirements.md`
- `.github/copilot-instructions.md` (Architecture Instructions)

## Workflow

1. Identify affected components and responsibilities.
2. Trace request, state, data, and response flows.
3. Define error and edge-case behavior.
4. Assess security, reliability, observability, and testability.
5. Record decisions and rejected alternatives.

## Validation Checklist

- [ ] Every requirement maps to a component or explicit cross-cutting concern.
- [ ] Interfaces and state ownership are defined.
- [ ] Error and Not Found behavior is described.
- [ ] Security and privacy are considered.
- [ ] Mermaid diagrams match written architecture.

## Expected Output

- `docs/architecture.md`

