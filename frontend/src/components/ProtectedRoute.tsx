/** Protected route component for the conversational frontend */
import React from 'react';
import { useRouter } from 'next/router';
import { useAuth } from '../hooks/useAuth';

// Define the props interface for ProtectedRoute
interface ProtectedRouteProps {
  children: React.ReactNode;
  fallback?: React.ReactNode;
  redirectTo?: string;
}

/**
 * ProtectedRoute component that checks if the user is authenticated
 * before rendering the children content
 */
export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({
  children,
  fallback = <div>Loading...</div>,
  redirectTo = '/login'
}) => {
  const router = useRouter();
  const { state } = useAuth();
  const { isAuthenticated, isLoading } = state;

  // Show loading state while checking authentication
  if (isLoading) {
    return <>{fallback}</>;
  }

  // Redirect to login if user is not authenticated
  if (!isAuthenticated) {
    // Store the attempted route for redirect after login
    const returnUrl = router.asPath !== '/' ? router.asPath : undefined;

    // Redirect to login page with return URL
    if (returnUrl) {
      router.replace(`${redirectTo}?return=${encodeURIComponent(returnUrl)}`);
    } else {
      router.replace(redirectTo);
    }

    return <>{fallback}</>;
  }

  // Render the protected content if user is authenticated
  return <>{children}</>;
};