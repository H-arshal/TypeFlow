import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Keyboard, Mail, Lock, AlertCircle, ArrowRight, CheckCircle2, Zap } from 'lucide-react';

export default function RegisterPage() {
    const [email, setEmail] = useState('');
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [error, setError] = useState('');
    const [status, setStatus] = useState<'idle' | 'loading'>('idle');

    const { register } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');

        if (password !== confirmPassword) {
            setError('Passwords do not match');
            return;
        }

        if (password.length < 8) {
            setError('Password must be at least 8 characters');
            return;
        }

        setStatus('loading');

        try {
            await register(email, username, password);
            navigate('/');
        } catch (err: any) {
            setError(err.message || 'Registration failed');
        } finally {
            setStatus('idle');
        }
    };

    const isloading = status === 'loading';

    return (
        <div className="min-h-screen flex items-center justify-center p-4 bg-[var(--bg-page)] font-sans">
            <div className="w-full max-w-lg animate-fade-in py-8">
                {/* Logo & Header */}
                <div className="text-center mb-8">
                    <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-[var(--primary)] text-white shadow-lg mb-4">
                        <Keyboard size={32} />
                    </div>
                    <h1 className="text-3xl font-bold text-[var(--text-primary)] tracking-tight">
                        Join TypeFlow
                    </h1>
                    <p className="text-[var(--text-secondary)] mt-2">
                        Start your journey to 100+ WPM
                    </p>
                </div>

                {/* Main Card */}
                <div className="pro-card p-8 bg-[var(--bg-card)]">
                    <h2 className="text-xl font-semibold mb-6 text-[var(--text-primary)]">
                        Create New Account
                    </h2>

                    <form onSubmit={handleSubmit} className="space-y-6">
                        {error && (
                            <div className="p-4 rounded-lg bg-red-50 border border-red-100 flex items-start gap-3 text-red-600 text-sm">
                                <AlertCircle size={18} className="shrink-0 mt-0.5" />
                                <span>{error}</span>
                            </div>
                        )}

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <div>
                                <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2 ml-1">
                                    Username
                                </label>
                                <div className="relative group">
                                    <span className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)] group-focus-within:text-[var(--primary)] transition-colors">
                                        <Keyboard size={18} />
                                    </span>
                                    <input
                                        type="text"
                                        required
                                        value={username}
                                        onChange={(e) => setUsername(e.target.value)}
                                        placeholder="Choose a username"
                                        className="w-full pl-11 pr-4 py-2.5 bg-[var(--bg-input)] border border-[var(--border-subtle)] rounded-lg text-[var(--text-primary)] focus:ring-2 focus:ring-[var(--primary)] focus:border-transparent outline-none transition-all placeholder:text-[var(--text-muted)]"
                                    />
                                </div>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2 ml-1">
                                    Email Address
                                </label>
                                <div className="relative group">
                                    <span className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)] group-focus-within:text-[var(--primary)] transition-colors">
                                        <Mail size={18} />
                                    </span>
                                    <input
                                        type="email"
                                        required
                                        value={email}
                                        onChange={(e) => setEmail(e.target.value)}
                                        placeholder="Enter your email"
                                        className="w-full pl-11 pr-4 py-2.5 bg-[var(--bg-input)] border border-[var(--border-subtle)] rounded-lg text-[var(--text-primary)] focus:ring-2 focus:ring-[var(--primary)] focus:border-transparent outline-none transition-all placeholder:text-[var(--text-muted)]"
                                    />
                                </div>
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5 ml-1">
                                Password
                            </label>
                            <div className="relative group">
                                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)] group-focus-within:text-[var(--primary)] transition-colors">
                                    <Lock size={18} />
                                </span>
                                <input
                                    type="password"
                                    required
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    placeholder="Create a strong password"
                                    className="w-full pl-11 pr-4 py-2.5 bg-[var(--bg-input)] border border-[var(--border-subtle)] rounded-lg text-[var(--text-primary)] focus:ring-2 focus:ring-[var(--primary)] focus:border-transparent outline-none transition-all placeholder:text-[var(--text-muted)]"
                                />
                            </div>

                            <div className="mt-4 flex flex-wrap gap-4 text-xs font-medium">
                                <div className={`flex items-center gap-1.5 ${password.length >= 8 ? 'text-[var(--success)]' : 'text-[var(--text-muted)]'}`}>
                                    <CheckCircle2 size={14} />
                                    <span>8+ characters</span>
                                </div>
                                <div className={`flex items-center gap-1.5 ${password.length > 0 && confirmPassword === password ? 'text-[var(--success)]' : 'text-[var(--text-muted)]'}`}>
                                    <CheckCircle2 size={14} />
                                    <span>Passwords match</span>
                                </div>
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-[var(--text-secondary)] mb-1.5 ml-1">
                                Confirm Password
                            </label>
                            <div className="relative group">
                                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)] group-focus-within:text-[var(--primary)] transition-colors">
                                    <Lock size={18} />
                                </span>
                                <input
                                    type="password"
                                    required
                                    value={confirmPassword}
                                    onChange={(e) => setConfirmPassword(e.target.value)}
                                    placeholder="Confirm your password"
                                    className="w-full pl-11 pr-4 py-2.5 bg-[var(--bg-input)] border border-[var(--border-subtle)] rounded-lg text-[var(--text-primary)] focus:ring-2 focus:ring-[var(--primary)] focus:border-transparent outline-none transition-all placeholder:text-[var(--text-muted)]"
                                />
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={isloading || password.length < 8 || password !== confirmPassword}
                            className="w-full py-3.5 px-4 bg-[var(--primary)] hover:bg-[var(--primary-hover)] text-white font-bold rounded-lg shadow-md hover:shadow-lg active:scale-[0.98] transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 group mt-6 h-[52px]"
                        >
                            {isloading ? (
                                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                            ) : (
                                <>
                                    Create Account
                                    <ArrowRight size={20} className="group-hover:translate-x-1 transition-transform" />
                                </>
                            )}
                        </button>
                    </form>

                    <div className="mt-10 pt-6 border-t border-[var(--border-subtle)] text-center">
                        <p className="text-[var(--text-secondary)] text-sm">
                            Already have an account?{' '}
                            <Link
                                to="/login"
                                className="text-[var(--primary)] font-bold hover:underline"
                            >
                                Sign In
                            </Link>
                        </p>
                    </div>
                </div>

                {/* Benefits Footer */}
                <div className="mt-10 grid grid-cols-2 gap-4">
                    <div className="p-4 bg-white/50 rounded-xl border border-[var(--border-subtle)] flex flex-col items-center text-center">
                        <div className="w-10 h-10 rounded-full bg-blue-50 text-[var(--primary)] flex items-center justify-center mb-2">
                            <Zap size={18} />
                        </div>
                        <h4 className="text-sm font-bold text-[var(--text-primary)]">Skill Tracking</h4>
                        <p className="text-xs text-[var(--text-secondary)]">AI-powered analytics</p>
                    </div>
                    <div className="p-4 bg-white/50 rounded-xl border border-[var(--border-subtle)] flex flex-col items-center text-center">
                        <div className="w-10 h-10 rounded-full bg-emerald-50 text-[var(--success)] flex items-center justify-center mb-2">
                            <CheckCircle2 size={18} />
                        </div>
                        <h4 className="text-sm font-bold text-[var(--text-primary)]">Personalized</h4>
                        <p className="text-xs text-[var(--text-secondary)]">Adaptive exercises</p>
                    </div>
                </div>

                <p className="mt-10 text-center text-xs text-[var(--text-muted)] uppercase tracking-widest font-medium">
                    &copy; 2025 TypeFlow
                </p>
            </div>
        </div>
    );
}
