# Quickstart Guide: Conversational Frontend (OpenAI ChatKit TODO App)

## Overview
This guide provides the essential information needed to get the Conversational Frontend up and running locally for development and testing.

## Prerequisites
- Node.js 18+ with npm or yarn
- Access to OpenAI ChatKit framework
- Better Auth account and configuration
- Access to the backend API server
- Git for version control

## Setup Instructions

### 1. Clone and Navigate to Frontend Directory
```bash
cd frontend
```

### 2. Install Dependencies
```bash
npm install
# or
yarn install
```

### 3. Environment Configuration
Create a `.env.local` file in the frontend directory with the following variables:

```env
# Better Auth Configuration
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3001
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your-secret-key

# Backend API Configuration
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
BACKEND_API_URL=http://localhost:8000

# OpenAI Configuration (if directly integrating)
OPENAI_API_KEY=your-openai-api-key

# Domain Configuration for Production
NEXT_PUBLIC_ALLOWED_DOMAINS=localhost,127.0.0.1
```

### 4. Better Auth Setup
The application uses Better Auth for authentication. Make sure to:

1. Configure your domain allowlist in your Better Auth dashboard
2. Add your development and production domains to the allowed domains
3. Set up any social login providers if needed

### 5. Run the Development Server
```bash
npm run dev
# or
yarn dev
```

The application will start on `http://localhost:3000`

## Key Architecture Points

### OpenAI ChatKit Integration
The frontend uses OpenAI ChatKit for the conversational interface:
- The chat UI is built using ChatKit components
- Messages are managed through ChatKit's state management
- Natural language processing is handled by the backend AI service

### Authentication Flow
1. Better Auth handles user authentication
2. Authentication context is maintained throughout the session
3. All API requests include proper authentication headers
4. Session management follows Best Practices for security

### Responsive Design
- Mobile-first responsive design approach
- Touch-friendly interface elements
- Optimized for various screen sizes and orientations
- Subtle animations enhance user experience without distraction

## Running in Production

### 1. Domain Configuration
For production deployment, ensure proper domain configuration:

```env
# Production environment variables
NEXT_PUBLIC_BETTER_AUTH_URL=https://yourdomain.com
NEXTAUTH_URL=https://yourdomain.com
NEXT_PUBLIC_ALLOWED_DOMAINS=yourdomain.com,www.yourdomain.com
```

### 2. Better Auth Domain Allowlist
Add your production domain to the Better Auth domain allowlist in your dashboard.

### 3. Build and Deploy
```bash
npm run build
npm start
# or for yarn
yarn build
yarn start
```

## API Interaction Examples

### Chat Messages Flow
The frontend communicates with the backend through a stateless API:

1. User types message in ChatKit interface
2. Message is sent to backend API with authentication token
3. Backend processes with AI and returns response
4. Response is displayed in ChatKit interface
5. Conversation history is maintained in component state

### Error Handling
The system handles various error scenarios:
- Authentication failures with redirect to login
- Network errors with appropriate user messaging
- AI service unavailability with graceful degradation
- Invalid inputs with user-friendly error messages

## Development Best Practices

### Component Structure
- Pages in `pages/` or `app/` directory depending on Next.js version
- Components in `components/` directory organized by feature
- API calls in `lib/` or `utils/` directory
- Styles in `styles/` directory with modular CSS/Sass

### Security
- Never expose sensitive keys in frontend code
- Use environment variables for configuration
- Implement proper authentication checks
- Sanitize user inputs before displaying

### UI/UX
- Maintain consistent design language
- Use subtle animations for enhanced experience
- Implement proper loading states
- Ensure accessibility compliance

## Troubleshooting

### Common Issues
- **Authentication**: Verify domain is in Better Auth allowlist
- **API Connection**: Check BACKEND_API_URL is correctly configured
- **ChatKit**: Ensure proper API keys and permissions
- **Deployment**: Verify domain configuration matches deployed URL

### Logging
- Console logs for development debugging
- Error boundaries for production error handling
- Analytics for user interaction tracking (if implemented)