/** Loading spinner component for the conversational frontend */
import React from 'react';
import classNames from 'classnames';

// Define the props for the loading spinner component
interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  variant?: 'primary' | 'secondary';
  centered?: boolean;
  message?: string;
  className?: string;
}

// LoadingSpinner component implementation
const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'md',
  variant = 'primary',
  centered = false,
  message,
  className = ''
}) => {
  // Define size classes
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12'
  };

  // Define spinner classes based on variant
  const variantClasses = {
    primary: 'animate-spin text-blue-600',
    secondary: 'animate-spin text-gray-600'
  };

  // Combine all classes
  const spinnerClasses = classNames(
    'inline-block border-4 border-current border-t-transparent rounded-full',
    sizeClasses[size],
    variantClasses[variant],
    className
  );

  const containerClasses = classNames(
    'flex flex-col items-center justify-center',
    centered ? 'absolute inset-0' : '',
    'text-center'
  );

  return (
    <div className={containerClasses}>
      <div className={spinnerClasses} role="status">
        <span className="sr-only">Loading...</span>
      </div>
      {message && (
        <p className="mt-2 text-sm text-gray-600">{message}</p>
      )}
    </div>
  );
};

export default LoadingSpinner;