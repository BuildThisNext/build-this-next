import React from 'react';
import '../styles/ErrorDisplay.css';

interface ErrorDisplayProps {
  error: string | null;
  onDismiss?: () => void;
  className?: string;
}

const ErrorDisplay: React.FC<ErrorDisplayProps> = ({ 
  error, 
  onDismiss, 
  className = '' 
}) => {
  if (!error) {
    return null;
  }

  return (
    <div className={`error-display ${className}`}>
      <div className="error-content">
        <span className="error-icon">⚠️</span>
        <span className="error-message">{error}</span>
        {onDismiss && (
          <button 
            className="error-dismiss" 
            onClick={onDismiss}
            aria-label="Dismiss error"
          >
            ×
          </button>
        )}
      </div>
    </div>
  );
};

export default ErrorDisplay;
