import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Building2, Eye, EyeOff, GraduationCap, Lock, Mail, User } from 'lucide-react';
import Navbar from '../components/Navbar';
import RobotMascot from '../components/RobotMascot';
import { useAuth } from '../context/AuthContext';
import { authApi } from '../services/api';

export default function Register() {
  const { loginSuccess } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    confirm_password: '',
    college: '',
    branch: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState('');

  const updateField = (key) => (e) => {
    setForm((prev) => ({ ...prev, [key]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setServerError('');

    if (!e.currentTarget.checkValidity()) {
      e.currentTarget.reportValidity();
      return;
    }
    if (form.password !== form.confirm_password) {
      setServerError('Password and Confirm Password must match.');
      return;
    }

    setSubmitting(true);
    try {
      const res = await authApi.register({
        ...form,
        name: form.name.trim(),
        email: form.email.trim(),
      });
      loginSuccess(res.data.token, res.data.user);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setServerError(
        err.response?.data?.error || 'Could not create account. Please review your details.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen surface-app flex flex-col">
      <Navbar />
      <div className="flex-1 flex items-center justify-center px-4 py-10 bg-gradient-to-br from-indigo-500/8 via-transparent to-violet-500/10">
        <div className="surface-card rounded-3xl p-8 w-full max-w-md space-y-5">
          <div className="text-center space-y-1.5">
            <div className="flex justify-center">
              <RobotMascot size={50} />
            </div>
            <h1 className="text-2xl font-extrabold text-main">Create Account</h1>
            <p className="text-sm text-muted">Start your interview preparation journey</p>
          </div>

          {serverError && (
            <div
              role="alert"
              className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/25 text-rose-600 dark:text-rose-300 text-sm"
            >
              {serverError}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-3.5">
            <div>
              <label htmlFor="reg-name" className="block text-sm font-medium text-main mb-1">
                Full Name
              </label>
              <div className="relative input-group">
                <User className="w-4 h-4 text-muted absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  id="reg-name"
                  name="name"
                  type="text"
                  required
                  minLength={2}
                  autoComplete="name"
                  enterKeyHint="next"
                  value={form.name}
                  onChange={updateField('name')}
                  placeholder="Apeksha Jain"
                  className="validated-input surface-input w-full pl-10 pr-4 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <p className="field-error">
                <span role="img" aria-label="Error">⚠️</span> Enter your full name (at least 2 characters).
              </p>
            </div>

            <div>
              <label htmlFor="reg-email" className="block text-sm font-medium text-main mb-1">
                Email Address
              </label>
              <span id="reg-email-hint" className="field-hint">
                Format: you@example.com
              </span>
              <div className="relative input-group">
                <Mail className="w-4 h-4 text-muted absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  id="reg-email"
                  name="email"
                  type="email"
                  required
                  autoComplete="username"
                  spellCheck={false}
                  enterKeyHint="next"
                  aria-describedby="reg-email-hint"
                  value={form.email}
                  onChange={updateField('email')}
                  placeholder="apeksha@college.edu"
                  className="validated-input surface-input w-full pl-10 pr-4 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <p className="field-error">
                <span role="img" aria-label="Error">⚠️</span> Enter an email address in the format you@example.com.
              </p>
            </div>

            <div>
              <label htmlFor="reg-password" className="block text-sm font-medium text-main mb-1">
                Password
              </label>
              <span id="reg-pw-rules" className="field-hint">
                At least 8 characters, including 1 letter and 1 number
              </span>
              <div className="relative input-group">
                <Lock className="w-4 h-4 text-muted absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  id="reg-password"
                  name="new-password"
                  type={showPassword ? 'text' : 'password'}
                  required
                  minLength={8}
                  pattern="(?=.*\d)(?=.*[A-Za-z]).{8,}"
                  autoComplete="new-password"
                  enterKeyHint="next"
                  aria-describedby="reg-pw-rules"
                  value={form.password}
                  onChange={updateField('password')}
                  placeholder="Create a strong password"
                  className="validated-input surface-input w-full pl-10 pr-11 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted hover:text-main cursor-pointer"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              <p className="field-error">
                <span role="img" aria-label="Error">⚠️</span> Password must be at least 8 characters with letters and numbers.
              </p>
            </div>

            <div>
              <label htmlFor="reg-confirm" className="block text-sm font-medium text-main mb-1">
                Confirm Password
              </label>
              <div className="relative input-group">
                <Lock className="w-4 h-4 text-muted absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  id="reg-confirm"
                  name="confirm_password"
                  type={showPassword ? 'text' : 'password'}
                  required
                  autoComplete="new-password"
                  enterKeyHint="next"
                  value={form.confirm_password}
                  onChange={updateField('confirm_password')}
                  placeholder="Re-enter your password"
                  className="validated-input surface-input w-full pl-10 pr-4 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label htmlFor="reg-college" className="block text-xs font-medium text-main mb-1">
                  College (Optional)
                </label>
                <div className="relative">
                  <Building2 className="w-4 h-4 text-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input
                    id="reg-college"
                    name="college"
                    type="text"
                    autoComplete="organization"
                    value={form.college}
                    onChange={updateField('college')}
                    placeholder="College name"
                    className="surface-input w-full pl-9 pr-3 py-2 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="reg-branch" className="block text-xs font-medium text-main mb-1">
                  Branch / Department
                </label>
                <div className="relative">
                  <GraduationCap className="w-4 h-4 text-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input
                    id="reg-branch"
                    name="branch"
                    type="text"
                    enterKeyHint="done"
                    value={form.branch}
                    onChange={updateField('branch')}
                    placeholder="CSE / IT"
                    className="surface-input w-full pl-9 pr-3 py-2 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="w-full py-3 mt-1 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white font-semibold text-sm shadow-md shadow-indigo-600/20 transition cursor-pointer"
            >
              {submitting ? 'Creating account…' : 'Create Account'}
            </button>
          </form>

          <p className="text-center text-sm text-muted">
            Already have an account?{' '}
            <Link to="/login" className="text-indigo-600 dark:text-indigo-400 font-semibold hover:underline">
              Login
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
