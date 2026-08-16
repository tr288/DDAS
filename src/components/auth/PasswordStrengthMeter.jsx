import React from 'react';

/**
 * Validates password against DDAS institutional security rules:
 * - Minimum 8 characters
 * - Uppercase letter
 * - Lowercase letter
 * - Digit/number
 * - Special character
 */
export function evaluatePassword(password) {
  const rules = [
    { id: 'length', label: 'At least 8 characters', pass: password.length >= 8 },
    { id: 'uppercase', label: 'Contains uppercase letter (A-Z)', pass: /[A-Z]/.test(password) },
    { id: 'lowercase', label: 'Contains lowercase letter (a-z)', pass: /[a-z]/.test(password) },
    { id: 'number', label: 'Contains number (0-9)', pass: /[0-9]/.test(password) },
    { id: 'special', label: 'Contains special character (!@#$%^&*)', pass: /[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]/.test(password) },
  ];

  const passedCount = rules.filter(r => r.pass).length;
  let score = 'Weak';
  let color = '#B71C1C';
  let width = '20%';

  if (passedCount === 5) {
    score = 'Strong';
    color = '#2E7D32';
    width = '100%';
  } else if (passedCount >= 3) {
    score = 'Medium';
    color = '#C49A5A';
    width = '65%';
  } else if (passedCount > 0) {
    score = 'Weak';
    color = '#D84315';
    width = `${passedCount * 20}%`;
  } else {
    score = 'Too Short';
    color = '#9E9E9E';
    width = '0%';
  }

  const isValid = passedCount === 5;

  return { rules, passedCount, score, color, width, isValid };
}

/**
 * Generates a random strong password meeting all institutional guidelines
 */
export function generateStrongPassword() {
  const uppers = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
  const lowers = 'abcdefghijkmnopqrstuvwxyz';
  const numbers = '23456789';
  const symbols = '!@#$%^&*()_+-=';

  let pwd = '';
  pwd += uppers.charAt(Math.floor(Math.random() * uppers.length));
  pwd += lowers.charAt(Math.floor(Math.random() * lowers.length));
  pwd += numbers.charAt(Math.floor(Math.random() * numbers.length));
  pwd += symbols.charAt(Math.floor(Math.random() * symbols.length));

  const allChars = uppers + lowers + numbers + symbols;
  for (let i = 4; i < 12; i++) {
    pwd += allChars.charAt(Math.floor(Math.random() * allChars.length));
  }

  // Shuffle string
  return pwd.split('').sort(() => 0.5 - Math.random()).join('');
}

export function PasswordStrengthMeter({ password }) {
  if (!password) return null;

  const { rules, score, color, width } = evaluatePassword(password);

  return (
    <div style={{ marginTop: '0.5rem' }}>
      <div className="strength-meter-container">
        <div
          className="strength-meter-bar"
          style={{ width, backgroundColor: color }}
        />
      </div>
      <div className="strength-label" style={{ color }}>
        Password Strength: <strong>{score}</strong>
      </div>

      <ul className="password-checklist">
        {rules.map(rule => (
          <li key={rule.id} className={rule.pass ? 'pass' : 'fail'}>
            <span>{rule.pass ? '✓' : '✗'}</span>
            <span>{rule.label}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
