import React from 'react';

function AuthCard({ title, subtitle, children }) {
  return (
    <div className="card auth-card" style={{ maxWidth: '480px', margin: '1.5rem auto' }}>
      {title && (
        <div style={{ textAlign: 'center', marginBottom: '1.25rem' }}>
          <h2 style={{ color: 'var(--color-primary-navy)', fontSize: '1.4rem', fontWeight: '700' }}>
            {title}
          </h2>
          {subtitle && (
            <p style={{ color: 'var(--color-text-muted)', fontSize: '0.85rem', marginTop: '0.25rem' }}>
              {subtitle}
            </p>
          )}
        </div>
      )}
      {children}
    </div>
  );
}

export default AuthCard;
