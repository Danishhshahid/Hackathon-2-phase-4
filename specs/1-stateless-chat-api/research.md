# Research: Stateless Conversational Backend (FastAPI + OpenAI Agents SDK)

## Overview
This document consolidates research findings for implementing a stateless conversational backend with FastAPI and OpenAI Agents SDK.

## Key Technology Decisions

### 1. FastAPI Framework Choice
**Decision**: Use FastAPI for the backend API
**Rationale**: FastAPI offers excellent async support, automatic API documentation, Pydantic integration, and high performance - all essential for a stateless conversational backend
**Alternatives considered**:
- Flask: Less suitable due to lack of native async support and slower performance
- Django: Too heavy-weight for an API-focused conversational backend
- Starlette: Lower-level than needed; FastAPI provides helpful abstractions

### 2. OpenAI Agents SDK Implementation
**Decision**: Use OpenAI Agents SDK for agent orchestration
**Rationale**: Official OpenAI solution that provides managed agent lifecycle, memory handling, and tool integration as specified in the requirements
**Alternatives considered**:
- Direct OpenAI API calls: Would require custom state management and lose advanced agent features
- LangChain: Introduces additional complexity and abstraction layer not required by the architecture

### 3. SQLModel for Data Layer
**Decision**: Use SQLModel as the ORM for database operations
**Rationale**: Created by the same developer as FastAPI, provides seamless Pydantic integration, and supports both SQLAlchemy and SQL constructs
**Alternatives considered**:
- Pure SQLAlchemy: Missing Pydantic integration that would complicate request/response handling
- Tortoise ORM: Async-native but lacks SQLModel's Pydantic integration and maturity

### 4. Neon Serverless PostgreSQL
**Decision**: Use Neon Serverless PostgreSQL for the database
**Rationale**: Serverless nature aligns perfectly with stateless architecture requirements, provides automatic scaling and connection management
**Alternatives considered**:
- Traditional PostgreSQL: Requires manual connection pool management
- SQLite: Insufficient for concurrent access needed in conversational backend
- MongoDB: Doesn't align with relational needs of conversation/message entities

### 5. Better Auth with JWT
**Decision**: Implement authentication via Better Auth (JWT-based)
**Rationale**: Provides stateless JWT authentication that fits the architecture, with easy integration into FastAPI
**Alternatives considered**:
- OAuth2 with password flow: More complex to implement and manage
- Session-based auth: Contradicts stateless architecture requirements

## State Management Pattern

### Stateless Request Cycle
**Decision**: Implement stateless request handling with full conversation history loading
**Rationale**: Aligns with architectural decision record (ADR-004) and ensures horizontal scalability
**Pattern**:
1. Receive chat request with JWT authentication
2. Extract user ID from JWT
3. Fetch complete conversation history from database
4. Pass history to OpenAI Agent SDK for processing
5. Store user message and agent response to database
6. Return agent response to client

**Challenges and Solutions**:
- Challenge: Performance impact from repeated DB fetches
- Solution: Optimize queries with proper indexing and efficient data loading patterns

- Challenge: Large conversation histories may exceed agent context limits
- Solution: Implement conversation history truncation strategies while preserving essential context

## API Design Considerations

### Single Chat Endpoint
**Decision**: Implement a single POST /api/chat endpoint as specified
**Rationale**: Simplifies the API surface while supporting the core conversational functionality
**Additional considerations**:
- Will need conversation ID parameter to identify conversation thread
- Should support streaming responses for better user experience

### Error Handling Strategy
**Decision**: Comprehensive error handling covering network, authentication, and agent processing failures
**Rationale**: Critical for maintaining conversation integrity and providing good user experience
**Patterns**:
- Database connectivity errors: Return appropriate HTTP codes without corrupting conversation state
- Agent processing timeouts: Implement with configurable timeout values
- Authentication failures: Consistent 401 responses as per constitutional requirements

## Deployment and Scalability

### Horizontal Scaling Requirements
**Decision**: Ensure no shared state between instances
**Rationale**: Critical for achieving the scalability goals specified in requirements
**Implementation approach**:
- Database as single source of truth for all conversation state
- No session affinity needed in load balancer
- State synchronization handled entirely by database transactions

## Security Considerations

### Data Isolation
**Decision**: Implement strict user-level data access controls
**Rationale**: Required by constitutional requirements and essential for privacy
**Implementation**:
- All database queries filtered by user ID
- Conversation access restricted to owner user
- Authorization checks applied at service layer

### Rate Limiting
**Decision**: Plan for rate limiting to prevent abuse
**Rationale**: Essential for production conversational backend
**Implementation**: Could leverage FastAPI middleware or integrate with authentication provider

## Next Steps

This research confirms the feasibility of the stateless conversational backend architecture and validates the technology choices. The next phase will involve creating the data models, API contracts, and quickstart guide.