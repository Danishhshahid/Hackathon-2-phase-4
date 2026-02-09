---
name: backend-skill
description: Build backend services by generating routes, handling requests and responses, and connecting to databases.
---

# Backend Skill

## Instructions

1. **Project Structure**
   - Separate routes, controllers, services, and data layers
   - Keep business logic out of route definitions
   - Use environment-based configuration

2. **Routing**
   - Define RESTful routes (GET, POST, PUT, DELETE)
   - Use clear and consistent URL naming
   - Group routes by resource
   - Version APIs when necessary

3. **Request Handling**
   - Parse request parameters, body, and headers
   - Validate input data before processing
   - Handle authentication and authorization middleware
   - Enforce rate limits where needed

4. **Response Handling**
   - Return consistent response formats
   - Use proper HTTP status codes
   - Handle errors gracefully
   - Avoid leaking internal error details

5. **Database Connectivity**
   - Establish and manage DB connections
   - Use repositories or services for DB access
   - Handle connection pooling
   - Close connections safely on shutdown

6. **Error Handling & Logging**
   - Centralized error handling middleware
   - Structured logging for requests and errors
   - Distinguish client vs server errors

7. **Performance & Security**
   - Avoid blocking operations
   - Sanitize inputs
   - Protect against common vulnerabilities
   - Optimize critical paths

## Best Practices
- Keep routes thin and logic layered
- Validate everything, trust nothing
- Return predictable API responses
- Fail fast and log clearly
- Write code as if someone else must maintain it

## Example Structure
```ts
// routes
GET /api/users
POST /api/users

// controller
export async function getUsers(req, res) {
  const users = await userService.findAll()
  res.status(200).json({ data: users })
}

// db connection
import { db } from "./db"
