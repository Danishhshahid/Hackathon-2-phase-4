# Quickstart: Modern TODO Frontend Development

**Feature**: 3-todo-frontend
**Date**: 2026-01-16
**Purpose**: Guide for setting up and developing the TODO frontend application

## Prerequisites

- Node.js 20+ installed
- npm or pnpm package manager
- Backend API running at `http://localhost:8000` (from 1-task-backend)
- JWT authentication enabled on backend (from 2-jwt-auth)
- Git for version control

## Setup Instructions

### Step 1: Create Next.js Project

```bash
# Create new Next.js project with TypeScript
npx create-next-app@latest frontend --typescript --tailwind --app --no-src-dir

cd frontend
```

### Step 2: Install Dependencies

```bash
# Core dependencies
npm install @tanstack/react-query framer-motion lucide-react

# Better Auth (authentication)
npm install better-auth

# Development dependencies
npm install -D @types/node @types/react @types/react-dom
```

### Step 3: Configure Environment Variables

Create `.env.local`:
```env
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth Configuration
BETTER_AUTH_SECRET=your-secret-key-here-min-32-chars
BETTER_AUTH_URL=http://localhost:3000

# JWT Configuration (must match backend)
NEXT_PUBLIC_JWT_SECRET=test-secret-key-for-development-min-32-characters-long-change-in-production
```

Create `.env.example`:
```env
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth Configuration
BETTER_AUTH_SECRET=your-secret-key-here-min-32-chars-CHANGE-IN-PRODUCTION
BETTER_AUTH_URL=http://localhost:3000

# JWT Configuration (must match backend)
NEXT_PUBLIC_JWT_SECRET=your-jwt-secret-here-MUST-MATCH-BACKEND
```

### Step 4: Configure Tailwind CSS

Update `tailwind.config.ts`:
```typescript
import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f0f9ff',
          100: '#e0f2fe',
          500: '#0ea5e9',
          600: '#0284c7',
          700: '#0369a1',
        },
      },
      animation: {
        'slide-in': 'slideIn 0.3s ease-out',
        'fade-in': 'fadeIn 0.2s ease-in',
      },
      keyframes: {
        slideIn: {
          '0%': { transform: 'translateY(20px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
export default config
```

### Step 5: Set Up Project Structure

```bash
# Create directory structure
mkdir -p app/(auth)/login app/(auth)/signup app/(dashboard)
mkdir -p components/ui components/tasks components/layout
mkdir -p lib/api lib/auth lib/utils
mkdir -p hooks
mkdir -p public/icons
```

### Step 6: Start Development Server

```bash
# Start Next.js development server
npm run dev
```

The app will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000 (must be running)

## Development Workflow

### Creating a New Component

```bash
# Example: Create TaskItem component
touch components/tasks/TaskItem.tsx
```

```typescript
// components/tasks/TaskItem.tsx
'use client';

import { motion } from 'framer-motion';
import { Check, Trash2, Edit } from 'lucide-react';
import type { Task } from '@/lib/api/types';

interface TaskItemProps {
  task: Task;
  onToggle: (id: string) => void;
  onDelete: (id: string) => void;
  onEdit: (task: Task) => void;
}

export function TaskItem({ task, onToggle, onDelete, onEdit }: TaskItemProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, x: -100 }}
      className="flex items-center gap-3 p-4 bg-white rounded-lg shadow"
    >
      {/* Component implementation */}
    </motion.div>
  );
}
```

### Testing API Integration

```bash
# Test backend API is running
curl http://localhost:8000/health

# Generate test JWT token (from backend)
cd ../backend
python tests/generate_test_token.py test_user_123 test-secret-key-for-development-min-32-characters-long-change-in-production

# Test authenticated endpoint
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Running Tests

```bash
# Run unit tests
npm run test

# Run E2E tests
npm run test:e2e

# Run tests in watch mode
npm run test:watch
```

## Common Development Tasks

### Adding a New API Endpoint

1. **Define TypeScript types** in `lib/api/types.ts`
2. **Add API method** in `lib/api/tasks.ts`
3. **Create React Query hook** in `hooks/useTasks.ts`
4. **Use in component** with optimistic updates

### Creating an Animated Component

```typescript
import { motion } from 'framer-motion';

const variants = {
  initial: { opacity: 0, scale: 0.9 },
  animate: { opacity: 1, scale: 1 },
  exit: { opacity: 0, scale: 0.9 },
};

export function AnimatedCard({ children }: { children: React.ReactNode }) {
  return (
    <motion.div
      variants={variants}
      initial="initial"
      animate="animate"
      exit="exit"
      transition={{ duration: 0.2 }}
    >
      {children}
    </motion.div>
  );
}
```

### Implementing Optimistic Updates

```typescript
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { taskAPI } from '@/lib/api/tasks';

export function useCreateTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: taskAPI.create,
    onMutate: async (newTask) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ['tasks'] });

      // Snapshot previous value
      const previousTasks = queryClient.getQueryData(['tasks']);

      // Optimistically update
      queryClient.setQueryData(['tasks'], (old: Task[]) => [
        ...old,
        { ...newTask, id: 'temp-id', created_at: new Date().toISOString() },
      ]);

      return { previousTasks };
    },
    onError: (err, newTask, context) => {
      // Rollback on error
      queryClient.setQueryData(['tasks'], context?.previousTasks);
    },
    onSettled: () => {
      // Refetch to sync with backend
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });
}
```

## Troubleshooting

### Issue: "CORS error when calling backend API"

**Cause**: Backend not configured to allow frontend origin

**Solution**:
1. Check backend `.env` has `CORS_ORIGINS=http://localhost:3000`
2. Restart backend server
3. Verify CORS middleware is enabled in backend

### Issue: "401 Unauthorized on API requests"

**Cause**: JWT token missing or invalid

**Solution**:
1. Verify Better Auth is configured correctly
2. Check JWT secret matches between frontend and backend
3. Ensure token is attached to requests in API client
4. Test token generation with backend script

### Issue: "Animations are janky on mobile"

**Cause**: Too many animations or heavy components

**Solution**:
1. Use `transform` and `opacity` only (GPU-accelerated)
2. Reduce number of animated elements
3. Test on real mobile device
4. Enable "Reduce motion" accessibility setting

### Issue: "Optimistic updates not reverting on error"

**Cause**: Error handling not configured correctly

**Solution**:
1. Ensure `onError` callback is defined in mutation
2. Check `context` is returned from `onMutate`
3. Verify `previousTasks` is restored correctly
4. Test error scenarios with network throttling

## Performance Optimization

### Bundle Analysis

```bash
# Analyze bundle size
npm run build
npm run analyze
```

### Optimization Checklist

- [ ] Use dynamic imports for heavy components
- [ ] Optimize images with Next.js Image component
- [ ] Enable React Query devtools only in development
- [ ] Tree-shake unused Lucide icons
- [ ] Minimize Framer Motion bundle with selective imports
- [ ] Use server components where possible
- [ ] Implement route-based code splitting

## Deployment

### Build for Production

```bash
# Create production build
npm run build

# Test production build locally
npm run start
```

### Environment Variables for Production

```env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
BETTER_AUTH_SECRET=production-secret-key-min-32-chars
BETTER_AUTH_URL=https://yourdomain.com
NEXT_PUBLIC_JWT_SECRET=production-jwt-secret-MUST-MATCH-BACKEND
```

## Next Steps

1. ✅ Setup complete - Development environment ready
2. → Implement authentication flow (login, signup)
3. → Build task list UI with animations
4. → Implement CRUD operations with optimistic updates
5. → Add mobile responsiveness
6. → Test and polish UX
7. → Deploy to production
