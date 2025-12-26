import { useState, useEffect, useCallback } from 'react';
import { useKeystrokeCapture } from '../hooks/useKeystrokeCapture';
import { api } from '../services/apiClient';
import type { Exercise } from '../services/apiClient';
import { Zap, Target, BarChart3, X, Trophy, Keyboard, AlertCircle, RotateCcw, Pause, Play, Clock, RefreshCw } from 'lucide-react';


interface TypingInterfaceProps {
    userId: string;
    onSessionEnd?: (stats: { accuracy: number; wpm: number }) => void;
}

export function TypingInterface({ userId, onSessionEnd }: TypingInterfaceProps) {
    const [exercise, setExercise] = useState<Exercise | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [showResults, setShowResults] = useState(false);
    const [difficulty, setDifficulty] = useState<'easy' | 'medium' | 'hard'>('medium');
    const [isAdaptive, setIsAdaptive] = useState(false);
    const [isPaused, setIsPaused] = useState(false);
    const [elapsedTime, setElapsedTime] = useState(0);
    const [sessionStarted, setSessionStarted] = useState(false);

    useEffect(() => {
        loadExercise();
    }, []);

    // Timer effect
    useEffect(() => {
        let interval: number;
        if (sessionStarted && !isPaused && !showResults) {
            interval = window.setInterval(() => {
                setElapsedTime(prev => prev + 1);
            }, 1000);
        }
        return () => clearInterval(interval);
    }, [sessionStarted, isPaused, showResults]);

    const loadExercise = async (newDifficulty?: 'easy' | 'medium' | 'hard', adaptive?: boolean) => {
        setIsLoading(true);
        setError(null);
        setElapsedTime(0);
        setSessionStarted(false);
        setIsPaused(false);
        try {
            await api.seedExercises().catch(() => { });
            const selectedDifficulty = newDifficulty || difficulty;
            const useAdaptive = adaptive !== undefined ? adaptive : isAdaptive;

            let ex: Exercise;
            if (useAdaptive && userId) {
                ex = await api.getAdaptiveExercise(userId, selectedDifficulty);
            } else {
                ex = await api.getRandomExercise(selectedDifficulty);
            }
            setExercise(ex);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to load exercise. Is the backend running?');
            console.error(err);
        } finally {
            setIsLoading(false);
        }
    };

    const { currentPosition, isComplete, stats, reset, endSession } = useKeystrokeCapture({
        userId,
        exerciseText: exercise?.text || '',
        batchSize: 10,
        isPaused,
    });

    // Start session on first keystroke
    useEffect(() => {
        if (currentPosition > 0 && !sessionStarted) {
            setSessionStarted(true);
        }
    }, [currentPosition, sessionStarted]);

    useEffect(() => {
        if (isComplete && exercise) {
            setShowResults(true);
            endSession().then(() => {
                onSessionEnd?.({ accuracy: stats.accuracy, wpm: stats.wpm });
            });
        }
    }, [isComplete, exercise]);

    const handleRestart = async () => {
        setShowResults(false);
        reset();
        await loadExercise();
    };

    const handleNewSession = async () => {
        reset();
        await loadExercise();
    };

    const handleDifficultyChange = (newDifficulty: 'easy' | 'medium' | 'hard') => {
        setDifficulty(newDifficulty);
        reset();
        loadExercise(newDifficulty);
    };

    const handleAdaptiveToggle = () => {
        const nextState = !isAdaptive;
        setIsAdaptive(nextState);
        reset();
        loadExercise(difficulty, nextState);
    };

    const handleRetry = () => {
        loadExercise();
    };

    const togglePause = useCallback(() => {
        if (!showResults && sessionStarted) {
            setIsPaused(prev => !prev);
        }
    }, [showResults, sessionStarted]);

    // Pause with Escape key
    useEffect(() => {
        const handleKeyDown = (e: KeyboardEvent) => {
            if (e.key === 'Escape') {
                togglePause();
            }
        };
        window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [togglePause]);

    const formatTime = (seconds: number): string => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="flex flex-col items-center gap-4">
                    <div className="animate-spin rounded-full h-10 w-10 border-[3px] border-slate-200 border-t-[var(--primary)]"></div>
                    <p className="text-[var(--text-secondary)] font-medium text-sm">Loading session...</p>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="pro-card p-8 text-center border-l-4 border-l-red-500">
                <div className="flex justify-center mb-4">
                    <div className="w-12 h-12 rounded-full bg-red-50 flex items-center justify-center text-red-500">
                        <X className="w-6 h-6" />
                    </div>
                </div>
                <p className="text-[var(--text-primary)] mb-6 font-medium">{error}</p>
                <button
                    onClick={handleRetry}
                    className="px-6 py-2.5 bg-red-600 hover:bg-red-700 text-white rounded-lg font-medium transition-colors inline-flex items-center gap-2"
                >
                    <RotateCcw className="w-4 h-4" />
                    Try Again
                </button>
            </div>
        );
    }

    if (!exercise) return null;

    return (
        <div className="w-full">
            {/* Top Control Bar */}
            <div className="flex items-center justify-between mb-10">
                {/* Difficulty Selector */}
                <div className="flex items-center gap-3">
                    <span className="text-sm font-semibold text-[var(--text-secondary)] uppercase tracking-wider">Difficulty</span>
                    <div className="flex bg-slate-100/80 p-1 rounded-full border border-slate-200 shadow-inner">
                        {(['easy', 'medium', 'hard'] as const).map((level) => (
                            <button
                                key={level}
                                onClick={() => handleDifficultyChange(level)}
                                className={`px-4 py-1.5 rounded-full text-sm font-bold transition-all duration-300 ease-out transform ${difficulty === level
                                    ? level === 'easy'
                                        ? 'bg-gradient-to-r from-emerald-400 to-emerald-500 text-white shadow-lg scale-105'
                                        : level === 'medium'
                                            ? 'bg-gradient-to-r from-amber-400 to-amber-500 text-white shadow-lg scale-105'
                                            : 'bg-gradient-to-r from-red-500 to-red-600 text-white shadow-lg scale-105'
                                    : 'text-slate-500 hover:text-slate-700 hover:bg-white/50'
                                    }`}
                            >
                                {level.charAt(0).toUpperCase() + level.slice(1)}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Adaptive Mode Toggle */}
                <div className="flex items-center gap-3">
                    <span className="text-sm font-semibold text-[var(--text-secondary)] uppercase tracking-wider">Mode</span>
                    <button
                        onClick={handleAdaptiveToggle}
                        className={`flex items-center gap-2 px-4 py-1.5 rounded-full text-sm font-bold transition-all duration-300 border ${isAdaptive
                            ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white shadow-lg border-blue-400 scale-105'
                            : 'bg-slate-50 text-slate-500 border-slate-200 hover:text-slate-700 hover:bg-white shadow-sm'
                            }`}
                        title={isAdaptive ? "Switch to Random Practice" : "Switch to Adaptive Practice (Targets your weak keys)"}
                    >
                        <Zap className={`w-3.5 h-3.5 ${isAdaptive ? 'fill-current' : ''}`} />
                        {isAdaptive ? 'Adaptive' : 'Random'}
                    </button>
                </div>

                {/* Timer & Controls */}
                <div className="flex items-center gap-3">
                    {/* Timer Display */}
                    <div className={`flex items-center gap-2 px-4 py-2 bg-slate-100 rounded-full border border-slate-200 ${sessionStarted && !isPaused ? 'animate-timer-pulse' : ''}`}>
                        <Clock className="w-4 h-4 text-slate-500" />
                        <span className="font-mono font-bold text-slate-700 text-sm min-w-[45px]">
                            {formatTime(elapsedTime)}
                        </span>
                    </div>

                    {/* Pause/Resume Button */}
                    <button
                        onClick={togglePause}
                        disabled={!sessionStarted || showResults}
                        className={`p-2.5 rounded-full transition-all duration-200 ${sessionStarted && !showResults
                            ? isPaused
                                ? 'bg-emerald-500 text-white hover:bg-emerald-600 shadow-md'
                                : 'bg-amber-500 text-white hover:bg-amber-600 shadow-md'
                            : 'bg-slate-100 text-slate-400 cursor-not-allowed'
                            }`}
                        title={isPaused ? 'Resume (Esc)' : 'Pause (Esc)'}
                    >
                        {isPaused ? <Play className="w-4 h-4" /> : <Pause className="w-4 h-4" />}
                    </button>

                    {/* New Session Button */}
                    <button
                        onClick={handleNewSession}
                        className="flex items-center gap-2 px-4 py-2 bg-slate-900 hover:bg-slate-800 text-white rounded-full font-medium text-sm transition-all shadow-md hover:shadow-lg"
                    >
                        <RefreshCw className="w-4 h-4" />
                        New
                    </button>
                </div>
            </div>

            {/* Improved Stats Layout - Grouped */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-5 mb-8">
                <StatCard
                    label="WPM"
                    value={stats.wpm.toFixed(0)}
                    color="blue"
                    icon={<Zap className="w-5 h-5" />}
                    tooltip="Words Per Minute - Your typing speed"
                />
                <StatCard
                    label="Accuracy"
                    value={`${stats.accuracy.toFixed(1)}%`}
                    color="green"
                    icon={<Target className="w-5 h-5" />}
                    tooltip="Percentage of correctly typed characters"
                />
                <StatCard
                    label="Progress"
                    value={`${stats.progress.toFixed(0)}%`}
                    color="purple"
                    icon={<BarChart3 className="w-5 h-5" />}
                    tooltip="How much of the text you've completed"
                />
                <StatCard
                    label="Errors"
                    value={stats.errorCount.toString()}
                    color="red"
                    icon={<AlertCircle className="w-5 h-5" />}
                    tooltip="Number of incorrect keystrokes"
                />
            </div>

            {/* Progress Bar with glow */}
            <div className="w-full h-3 bg-slate-100 rounded-full mb-10 overflow-hidden shadow-inner">
                <div
                    className="h-full bg-gradient-to-r from-[var(--primary)] to-blue-400 transition-all duration-300 ease-out rounded-full shadow-[0_0_12px_var(--primary)]"
                    style={{ width: `${stats.progress}%` }}
                />
            </div>

            {/* Typing Workspace */}
            <div className="pro-card p-12 mb-10 min-h-[320px] flex items-start justify-center relative overflow-hidden shadow-lg border-2 border-slate-100 bg-white">
                {/* Pause Overlay */}
                {isPaused && (
                    <div className="absolute inset-0 pause-overlay flex flex-col items-center justify-center z-10 animate-fade-in">
                        <div className="w-20 h-20 rounded-full bg-amber-100 flex items-center justify-center mb-4">
                            <Pause className="w-10 h-10 text-amber-600" />
                        </div>
                        <h3 className="text-2xl font-bold text-slate-800 mb-2">Paused</h3>
                        <p className="text-slate-600 mb-4">Press <kbd className="px-2 py-1 bg-slate-200 rounded font-mono text-sm">Esc</kbd> or click Resume to continue</p>
                        <button
                            onClick={togglePause}
                            className="flex items-center gap-2 px-6 py-3 bg-emerald-500 hover:bg-emerald-600 text-white rounded-lg font-bold transition-all shadow-lg"
                        >
                            <Play className="w-5 h-5" />
                            Resume
                        </button>
                    </div>
                )}

                <p className={`text-2xl leading-relaxed font-mono tracking-wide text-left max-w-4xl mx-auto select-none whitespace-pre-wrap ${isPaused ? 'blur-sm' : ''}`}>
                    {exercise.text.split('').map((char, index) => {
                        // Always use inline to ensure perfect text wrapping behavior
                        let className = 'transition-colors duration-150 ';

                        if (index < currentPosition) {
                            const isCorrect = stats.keystrokes[index]?.correct ?? true;
                            className += isCorrect
                                ? 'text-slate-400'
                                : 'text-red-500 bg-red-100 rounded';
                        } else if (index === currentPosition) {
                            // Current character highlight
                            className += 'bg-[var(--primary)] text-white px-1 rounded shadow-sm';
                        } else {
                            className += 'text-slate-700';
                        }

                        return (
                            <span key={index} className={className}>
                                {char}
                            </span>
                        );
                    })}
                </p>
            </div>

            {/* Instructions */}
            {!showResults && currentPosition === 0 && (
                <div className="text-center animate-fade-in">
                    <p className="text-[var(--text-secondary)] flex items-center justify-center gap-2 font-medium">
                        <Keyboard className="w-4 h-4" />
                        Start typing to begin • Press <kbd className="px-2 py-0.5 bg-slate-200 rounded font-mono text-xs">Esc</kbd> to pause
                    </p>
                </div>
            )}

            {/* Results Modal */}
            {showResults && (
                <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center z-50 animate-fade-in">
                    <div className="bg-white rounded-2xl max-w-md w-full mx-4 shadow-2xl transform scale-100 animate-in-zoom overflow-hidden border border-slate-100">
                        {/* Header with Trophy */}
                        <div className="px-8 pt-12 pb-8 text-center bg-white">
                            <div className="w-20 h-20 mx-auto mb-6 bg-emerald-50 rounded-full flex items-center justify-center">
                                <Trophy className="w-10 h-10 text-emerald-600 stroke-[2]" />
                            </div>
                            <h2 className="text-3xl font-bold text-slate-900 mb-3 tracking-tight">
                                Session Complete
                            </h2>
                            <p className="text-slate-500 text-lg">
                                Great job! Here are your stats.
                            </p>
                        </div>

                        {/* Stats Rows */}
                        <div className="px-6 pb-6 space-y-2">
                            <div className="border border-slate-100 rounded-xl overflow-hidden shadow-sm">
                                <ResultRow
                                    label="Typing Speed"
                                    value={`${stats.wpm.toFixed(0)}`}
                                    unit="WPM"
                                    icon={<Zap className="w-5 h-5 text-amber-500" />}
                                    highlight={stats.wpm >= 40}
                                />
                                <ResultRow
                                    label="Accuracy"
                                    value={`${stats.accuracy.toFixed(0)}`}
                                    unit="%"
                                    icon={<Target className="w-5 h-5 text-emerald-500" />}
                                    highlight={stats.accuracy >= 90}
                                />
                                <ResultRow
                                    label="Time"
                                    value={formatTime(elapsedTime)}
                                    unit=""
                                    icon={<Clock className="w-5 h-5 text-blue-500" />}
                                />
                                <ResultRow
                                    label="Error Rate"
                                    value={`${stats.errorCount}`}
                                    unit="misses"
                                    icon={<AlertCircle className="w-5 h-5 text-red-500" />}
                                />
                            </div>
                        </div>

                        {/* Footer Button */}
                        <div className="px-8 pb-10 pt-4">
                            <button
                                onClick={handleRestart}
                                className="group w-full py-4 bg-slate-900 hover:bg-slate-800 text-white rounded-xl font-bold text-lg transition-all duration-200 flex items-center justify-center gap-3 shadow-lg hover:shadow-xl"
                            >
                                <RotateCcw className="w-5 h-5 transition-transform group-hover:rotate-180 duration-500" />
                                Start New Session
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

// Enhanced Stat Card with Tooltip
function StatCard({
    label,
    value,
    color,
    icon,
    tooltip
}: {
    label: string;
    value: string;
    color: string;
    icon: React.ReactNode;
    tooltip?: string;
}) {
    const colorStyles: Record<string, { border: string; bg: string; text: string }> = {
        blue: { border: 'border-blue-200', bg: 'bg-blue-50/50', text: 'text-blue-600' },
        green: { border: 'border-emerald-200', bg: 'bg-emerald-50/50', text: 'text-emerald-600' },
        purple: { border: 'border-purple-200', bg: 'bg-purple-50/50', text: 'text-purple-600' },
        red: { border: 'border-red-200', bg: 'bg-red-50/50', text: 'text-red-600' },
    };

    const style = colorStyles[color] || colorStyles.blue;

    return (
        <div className={`group relative pro-card p-6 border-2 ${style.border} ${style.bg} flex flex-col items-center justify-center gap-3 transition-all duration-200 hover:shadow-lg hover:scale-[1.02] cursor-default`}>
            {tooltip && <div className="stat-tooltip">{tooltip}</div>}
            <div className={`${style.text} mb-1 transition-transform group-hover:scale-110`}>
                {icon}
            </div>
            <div className="space-y-1">
                <p className="text-xs uppercase tracking-wider text-slate-500 font-bold text-center">{label}</p>
                <p className="text-3xl font-bold text-slate-900 leading-none text-center">{value}</p>
            </div>
        </div>
    );
}

function ResultRow({
    label,
    value,
    unit,
    icon,
    highlight
}: {
    label: string;
    value: string;
    unit?: string;
    icon: React.ReactNode;
    highlight?: boolean;
}) {
    return (
        <div className="flex justify-between items-center py-5 border-b border-slate-100 last:border-0 hover:bg-slate-50/50 transition-colors px-5 group">
            <div className="flex items-center gap-3">
                <div className="transition-transform group-hover:scale-110">
                    {icon}
                </div>
                <span className="text-slate-600 font-medium text-lg">{label}</span>
            </div>
            <div className="flex items-baseline gap-1.5">
                <span className={`text-2xl font-bold transition-colors ${highlight ? 'text-emerald-600' : 'text-slate-900'}`}>
                    {value}
                </span>
                {unit && <span className="text-sm text-slate-500 font-medium">{unit}</span>}
            </div>
        </div>
    );
}

export default TypingInterface;
