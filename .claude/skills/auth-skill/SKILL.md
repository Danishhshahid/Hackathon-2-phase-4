---
name: auth-skill
description: Implement secure authentication systems including signup, signin, password hashing, JWT tokens, and Better Auth integration.
---

# Authentication Skill

## Instructions

1. **User Registration (Signup)**
   - Validate email and password
   - Enforce strong password rules
   - Hash passwords before storage
   - Prevent duplicate accounts

2. **User Login (Signin)**
   - Verify credentials securely
   - Protect against timing attacks
   - Return authenticated session or token

3. **Password Security**
   - Use modern hashing algorithms (bcrypt, argon2)
   - Never store plain-text passwords
   - Support password reset flows

4. **JWT Authentication**
   - Generate access tokens on login
   - Sign tokens with secret or private key
   - Set expiration and refresh strategy
   - Verify tokens on protected routes

5. **Session & Authorization**
   - Middleware for protected routes
   - Role-based access control (RBAC)
   - Token revocation handling

6. **Better Auth Integration**
   - Plug in Better Auth provider
   - Configure providers and callbacks
   - Sync users with database
   - Handle OAuth or magic links if enabled

## Best Practices
- Always hash and salt passwords
- Keep JWT payload minimal
- Store secrets in environment variables
- Use HTTPS only
- Rate-limit auth endpoints
- Log auth events, never credentials

## Example Structure
```ts
// signup
POST /auth/signup
{
  email: string
  password: string
}

// signin
POST /auth/signin
{
  email: string
  password: string
}

// protected route
GET /profile
Authorization: Bearer <JWT>
