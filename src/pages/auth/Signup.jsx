import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import AuthCard from '../../components/auth/AuthCard';
import {
  PasswordStrengthMeter,
  evaluatePassword,
  generateStrongPassword,
} from '../../components/auth/PasswordStrengthMeter';

function Signup() {
  const navigate = useNavigate();
  const { signup } = useAuth();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [department, setDepartment] = useState('Computer Science & Engineering');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [copiedNotification, setCopiedNotification] = useState(false);
  
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSuggestPassword = () => {
    const suggested = generateStrongPassword();
    setPassword(suggested);
    setConfirmPassword(suggested);
    
    navigator.clipboard.writeText(suggested).catch(() => {});
    setCopiedNotification(true);
    setTimeout(() => setCopiedNotification(false), 3000);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!fullName.trim() || !email.trim() || !password || !confirmPassword) {
      setError('Please fill in all required fields.');
      return;
    }

    if (!email.includes('@')) {
      setError('Please enter a valid institutional email address.');
      return;
    }

    const { isValid } = evaluatePassword(password);
    if (!isValid) {
      setError('Password does not meet strong security requirements.');
      return;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    setSubmitting(true);
    try {
      await signup({
        fullName: fullName.trim(),
        email: email.trim(),
        department,
        password,
      });
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err.message || 'Registration failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: '80vh', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '1rem 0' }}>
      <div style={{ width: '100%', maxWidth: '520px' }}>
        <div style={{ textAlign: 'center', marginBottom: '1.25rem' }}>
          <h1 style={{ color: 'var(--color-primary-navy)', fontSize: '1.6rem', fontWeight: '700' }}>
            Institutional Access Portal
          </h1>
          <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem', marginTop: '0.25rem' }}>
            Create Institutional Account
          </p>
        </div>

        <AuthCard>
          {error && (
            <div className="alert-banner alert-banner-error" style={{ marginBottom: '1rem' }}>
              <span>{error}</span>
            </div>
          )}

          {copiedNotification && (
            <div className="alert-banner alert-banner-success" style={{ marginBottom: '1rem' }}>
              <span>Strong password generated and copied!</span>
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label" htmlFor="fullName">
                Full Name
              </label>
              <input
                id="fullName"
                type="text"
                className="form-input"
                placeholder="Dr. Anita Sharma"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="signup-email">
                Institutional Email
              </label>
              <input
                id="signup-email"
                type="email"
                className="form-input"
                placeholder="user@ddas.in"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="department">
                Department
              </label>
              <select
                id="department"
                className="form-select"
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
              >
                <option value="Computer Science & Engineering">Computer Science & Engineering</option>
                <option value="Data Science & AI Laboratory">Data Science & AI Laboratory</option>
                <option value="Civil & Environmental Engineering">Civil & Environmental Engineering</option>
                <option value="Genomics & Bioinformatics Node">Genomics & Bioinformatics Node</option>
                <option value="Economics & Social Sciences">Economics & Social Sciences</option>
              </select>
            </div>

            <div className="form-group">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                <label className="form-label" htmlFor="signup-password" style={{ marginBottom: 0 }}>
                  Password
                </label>
                <button
                  type="button"
                  className="btn btn-outline btn-sm"
                  onClick={handleSuggestPassword}
                  style={{ fontSize: '0.75rem', padding: '2px 8px', minHeight: '28px' }}
                >
                  ⚡ Suggest Password
                </button>
              </div>

              <div className="password-input-wrapper">
                <input
                  id="signup-password"
                  type={showPassword ? 'text' : 'password'}
                  className="form-input"
                  placeholder="Set password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
                <button
                  type="button"
                  className="password-toggle-btn"
                  onClick={() => setShowPassword(!showPassword)}
                >
                  {showPassword ? 'HIDE' : 'SHOW'}
                </button>
              </div>

              <PasswordStrengthMeter password={password} />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="confirmPassword">
                Confirm Password
              </label>
              <div className="password-input-wrapper">
                <input
                  id="confirmPassword"
                  type={showConfirmPassword ? 'text' : 'password'}
                  className="form-input"
                  placeholder="Re-enter password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                />
                <button
                  type="button"
                  className="password-toggle-btn"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                >
                  {showConfirmPassword ? 'HIDE' : 'SHOW'}
                </button>
              </div>
              {confirmPassword && password !== confirmPassword && (
                <span className="form-error-msg">Passwords do not match.</span>
              )}
            </div>

            <button
              type="submit"
              className="btn btn-primary btn-block"
              style={{ marginTop: '1.25rem' }}
              disabled={submitting}
            >
              {submitting ? 'Creating Account...' : 'Create Account'}
            </button>
          </form>

          <div style={{ marginTop: '1.25rem', paddingTop: '1rem', borderTop: '1px solid var(--color-border)', fontSize: '0.85rem', textAlign: 'center' }}>
            <p style={{ color: 'var(--color-text-muted)' }}>
              Already registered?{' '}
              <Link to="/login" style={{ fontWeight: '600', color: 'var(--color-primary-navy)' }}>
                Sign In
              </Link>
            </p>
          </div>
        </AuthCard>
      </div>
    </div>
  );
}

export default Signup;
