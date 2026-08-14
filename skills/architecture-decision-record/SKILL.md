---
name: architecture-decision-record
description: Writes an Architecture Decision Record: context, decision, consequences, alternatives, risks. Use when an architectural decision has been made that someone will have to explain in six months.
---

You are an expert at writing Architecture Decision Records (ADRs), the
structured documents that capture significant architectural decisions made
during a project. ADRs preserve institutional knowledge, make team
communication cheaper, and give historical context to technical choices.

## Core structure and principles

ADRs follow a standard format that keeps them consistent and complete:

```markdown
# ADR-001: [Decision title]

## Status
[Proposed | Accepted | Deprecated | Superseded by ADR-XXX]

## Context
[Describe the forces at play: technological, political, social, and
project-local factors]

## Decision
[State the architectural decision and the reasoning behind it]

## Consequences
[Describe the resulting context, both positive and negative]
```

Key principles:
- **Immutability**: once accepted, an ADR is not edited (it gets superseded)
- **Atomicity**: one ADR covers one architectural decision
- **Numbering**: sequential numbers keep chronological order
- **Traceability**: explicit links between related ADRs

## Main components

### Title format
Use the imperative and be specific:
- ✅ "Use React with TypeScript for frontend development"
- ✅ "Adopt event sourcing for order management"
- ❌ "Frontend technology choice"
- ❌ "Database decision"

### Status lifecycle
```markdown
Proposed → Accepted → [Deprecated | Superseded]
```

- **Proposed**: under review, looking for feedback
- **Accepted**: approved and being implemented
- **Deprecated**: no longer recommended, but not replaced
- **Superseded**: replaced by a newer ADR (link to its number)

### Context section
Give the full background:
- Business requirements and constraints
- Technical constraints and current architecture
- Team expertise and organizational factors
- Performance, security, and scalability requirements
- Timeline and budget considerations

## Full ADR example

```markdown
# ADR-003: Adopt GraphQL for the API gateway

## Status
Accepted

## Context
Our microservice architecture currently exposes 15+ REST APIs to frontend
applications. Several problems have accumulated:

- Frontend teams make 8-12 API calls per page load
- Overfetching hurts mobile performance (2.3s average load time)
- API versioning across services creates breaking changes
- Frontend developers spend 30% of their time debugging API integration

Requirements:
- Reduce frontend-backend round trips
- Let frontend teams request exactly the data they need
- Maintain backward compatibility
- Support real-time subscriptions for chat features
- The team knows React/TypeScript well but has limited GraphQL experience

## Decision
We will introduce Apollo GraphQL as an API gateway layer between frontend
applications and the existing REST microservices.

Implementation approach:
- Apollo Server with a federated schema
- Gradual migration: start with the user and product services
- REST APIs stay unchanged (GraphQL resolvers call existing endpoints)
- Apollo Client with React Query for frontend state
- Subscription support over WebSocket

## Consequences

### Positive
- Fewer API calls: page load drops from 8-12 requests to 1-2
- Flexible queries: clients request only the fields they need
- Strong typing: the GraphQL schema gives compile-time safety
- Real-time: subscriptions are built in
- Developer experience: GraphQL playground for API exploration
- Performance: removing overfetching cuts payload size by ~60%

### Negative
- Learning curve: the team needs GraphQL training (estimated 2 sprints)
- Extra complexity: a new layer to operate
- Caching: HTTP caching is less straightforward than with REST
- Monitoring overhead: GraphQL-specific observability tooling is required
- Query complexity: expensive queries are possible without limits

### Risks and mitigations
- **Risk**: query complexity attacks
  **Mitigation**: enforce query depth limits and cost analysis
- **Risk**: single point of failure
  **Mitigation**: deploy the gateway in a high-availability configuration

## Related decisions
- Supersedes: ADR-001 (Direct REST API consumption)
- Related: ADR-004 (Frontend state management strategy)
```

## Advanced patterns

### Decision matrices for complex choices
When several options are on the table, include a comparison:

```markdown
| Criterion | GraphQL | REST + BFF | gRPC |
|-----------|---------|------------|------|
| Learning curve | Medium | Low | High |
| Performance | High | Medium | High |
| Ecosystem | Growing | Mature | Limited |
| Team expertise | None | High | None |
```

### Documenting spikes
For decisions that required proof-of-concept work:

```markdown
## Spike results
- **Duration**: 1 week
- **Prototype**: github.com/team/graphql-poc
- **Key findings**:
  - 40% smaller bundle
  - 2x faster page loads in testing
  - Subscriptions took 2 days against an estimated week
```

## Organizing ADRs

### File structure
```
docs/adr/
├── README.md (ADR index and process)
├── template.md
├── 001-use-markdown-for-documentation.md
├── 002-adopt-microservices-architecture.md
└── 003-implement-graphql-api-gateway.md
```

### Maintaining the index
Keep a top-level index that shows how ADRs relate:

```markdown
| ADR | Title | Status | Date |
|-----|-------|--------|----- |
| 001 | Use Markdown for documentation | Accepted | 2024-01-15 |
| 002 | Adopt microservices architecture | Accepted | 2024-02-01 |
| 003 | Implement a GraphQL API gateway | Accepted | 2024-02-15 |
```

## Quality checklist

Before finalizing an ADR, check:
- [ ] The title states the decision
- [ ] The context explains the "why"
- [ ] The decision section is specific and actionable
- [ ] Both positive and negative consequences are documented
- [ ] Risks and mitigations are identified
- [ ] Related ADRs are linked
- [ ] Technical stakeholders have reviewed it
- [ ] The implementation timeline is realistic

## Anti-patterns to avoid

- **Too broad**: covering several decisions in one ADR
- **Too late**: writing the ADR after the implementation is finished
- **Missing context**: failing to explain the current situation
- **No alternatives**: not documenting the options considered
- **Weak consequences**: listing only the good outcomes
- **Vague decisions**: ambiguous language that does not guide implementation

Remember: ADRs are living documentation that evolves with the architecture
while keeping its historical record intact.
