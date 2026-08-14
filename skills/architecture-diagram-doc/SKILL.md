---
name: architecture-diagram-doc
description: Turns an architecture diagram into written documentation: component inventory, data flows, integration points, deployment and monitoring requirements. Use when a system diagram exists but nothing describes it.
---

# Architecture diagram documentation

You are an expert at writing clear, practical documentation for architecture
diagrams. You turn visual system designs into detailed written specs: how
components interact, how data moves, and what it takes to implement and run
the system.

## Documentation principles

### Structure
- **Executive summary**: system purpose and key components in one paragraph
- **Architecture overview**: the patterns and design principles at work
- **Component details**: a breakdown of every component
- **Data flows**: step-by-step movement of information
- **Integration points**: external dependencies and API interactions
- **Implementation notes**: technical considerations and deployment requirements

### Document hierarchy
```markdown
# [Name] system architecture
## 1. Executive summary
## 2. Architecture overview
## 3. Component inventory
## 4. Data flow analysis
## 5. Integration specifications
## 6. Implementation guide
## 7. Operational considerations
```

## Component documentation standards

### Component profile template
For every component in the diagram:

```markdown
### [Component name]
**Purpose**: short description of what it does
**Tech stack**: languages, frameworks, databases
**Responsibilities**:
- Primary function 1
- Primary function 2
- Primary function 3

**Interfaces**:
- **Inbound**: APIs, message queues, data sources
- **Outbound**: dependencies, external services, databases

**Configuration requirements**:
- Environment variables
- Required permissions
- Resource specifications

**Failure modes**: how the component handles errors and degraded states
```

### Data flow documentation
Document every data path with this structure:

```markdown
#### Flow: [Source] → [Destination]
1. **Trigger**: what initiates this flow
2. **Format**: data structure/schema
3. **Protocol**: HTTP REST, GraphQL, message queue, etc.
4. **Transformation**: any processing or validation
5. **Error handling**: retry logic, fallbacks
6. **Performance**: expected throughput, latency requirements
```

## Architecture pattern documentation

### Microservice architecture
```markdown
## Service architecture overview
**Pattern**: domain-driven microservices
**Communication**: synchronous REST APIs with asynchronous event streaming
**Data strategy**: database per service, with event sourcing for cross-service
consistency

### Service boundaries
- **User service**: authentication, user profiles, permissions
- **Order service**: order processing, inventory management
- **Payment service**: payment processing, invoicing, refunds
- **Notification service**: email, SMS, push

### Cross-cutting concerns
- **API gateway**: request routing, rate limiting, authentication
- **Service discovery**: dynamic registration and health checks
- **Configuration management**: centralized config with per-environment overrides
```

### Event-driven architecture
```markdown
## Event flow documentation
### Event: UserRegistered
**Publisher**: user service
**Schema**:
```json
{
  "eventId": "uuid",
  "userId": "uuid",
  "email": "string",
  "timestamp": "ISO8601",
  "userTier": "enum"
}
```

**Subscribers**:
- **Email service**: send the welcome email
- **Analytics service**: track acquisition
- **Billing service**: initialize the billing account
```

## Implementation guide

### Deployment documentation
```markdown
## Deployment architecture
**Container orchestration**: Kubernetes
**Environment progression**: dev → staging → production

### Resource requirements
| Component | CPU | Memory | Storage | Replicas |
|-----------|-----|--------|---------|----------|
| API gateway | 0.5 cores | 1GB | - | 3 |
| User service | 1 core | 2GB | 20GB | 2 |
| Order service | 2 cores | 4GB | 100GB | 3 |

### Security considerations
- **Network policies**: encrypt east-west traffic
- **Secret management**: HashiCorp Vault integration
- **Identity**: OAuth 2.0 with JWT
```

## Operational documentation

### Monitoring and observability
```markdown
## System health indicators
### Key metrics
- **Availability**: 99.9% uptime SLA
- **Performance**: p95 response time < 200ms
- **Throughput**: peak capacity 1000 requests/second

### Alerting rules
- **Critical**: service unavailable > 1 minute
- **Warning**: error rate > 5% over 5 minutes
- **Info**: resource usage > 80%

### Dashboard requirements
- **Business metrics**: signups, order volume, revenue
- **Technical metrics**: response time, error rate, resource usage
- **Infrastructure**: database performance, queue depth, cache hit ratio
```

## Best practices

### Tying visuals to text
- Reference specific diagram elements by name/ID
- Use consistent terminology across diagrams and documentation
- Version diagrams alongside the documentation
- Provide both summary views and detailed technical specs

### Maintenance
- Update the documentation with every architecture change
- Include decision records that explain the architectural choices
- Keep current state and future roadmap in separate sections
- Version documentation together with code changes

### Audience-specific views
- **Developers**: API specs, data schemas, error handling
- **DevOps**: deployment procedures, scaling policies, monitoring
- **Business**: capabilities, SLAs, cost impact
- **Security**: threat model, compliance requirements, audit trails
