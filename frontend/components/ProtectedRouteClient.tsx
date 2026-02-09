'use client';

/** Protected route component for the conversational frontend using App Router */
import React, { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/src/hooks/useAuth';

// Define the props interface for ProtectedRouteClient
interface ProtectedRouteClientProps {
  children: React.ReactNode;
  fallback?: React.ReactNode;
  redirectTo?: string;
}

/**
 * ProtectedRouteClient component that checks if the user is authenticated
 * before rendering the children content in App Router
 */
export const ProtectedRouteClient: React.FC<ProtectedRouteClientProps> = ({
  children,
  fallback = <div>Loading...</div>,
  redirectTo = '/login'
}) => {
  const router = useRouter();
  const { state } = useAuth();
  const { isAuthenticated, isLoading } = state;

  // Redirect to login if user is not authenticated
  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.replace(redirectTo);
    }
  }, [isAuthenticated, isLoading, router, redirectTo]);

  // Show loading state while checking authentication
  if (isLoading) {
    return <>{fallback}</>;
  }

  // Redirect to login if user is not authenticated
  if (!isAuthenticated) {
    return <>{fallback}</>;
  }

  // Render the protected content if user is authenticated
  return <>{children}</>;
};