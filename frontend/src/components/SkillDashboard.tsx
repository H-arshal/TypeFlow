import { useState, useEffect } from 'react';
import { X, Target, Zap, AlertTriangle, TrendingUp, TrendingDown, Lightbulb, Clock, Keyboard } from 'lucide-react';
import { api } from '../services/apiClient';
import type { SkillProfile } from '../services/apiClient';
import KeyboardHeatmap from './KeyboardHeatmap';

interface SkillDashboardProps {
    userId: string;
    onClose: () => void;
}

export default function SkillDashboard({ userId, onClose }: SkillDashboardProps) {
    const [skillData, setSkillData] = useState<SkillProfile | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const fetchSkillProfile = async () => {
            try {
                setLoading(true);
                const data = await api.getSkillProfile(userId);
                setSkillData(data);
                setError(null);
            } catch (err: any) {
                if (err.response?.status === 404) {
                    setError('No typing data yet. Complete a typing session to see your skill analysis!');
                } else {
                    setError('Failed to load skill profile. Please try again.');
                }
                console.error('Error fetching skill profile:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchSkillProfile();
    }, [userId]);

    // Generate improvement tips based on skill data
    const generateTips = (data: SkillProfile): string[] => {
        const tips: string[] = [];

        if (data.weakest_keys.length > 0) {
            const weakKeys = data.weakest_keys.slice(0, 3).map(k => `'${k}'`).join(', ');
            tips.push(`Focus on practicing keys: ${weakKeys}`);
        }

        if (data.hardest_bigrams.length > 0) {
            tips.push(`Work on transitions: ${data.hardest_bigrams.slice(0, 2).join(', ')}`);
        }

        if (data.overall_skill < 0.5) {
            tips.push('Slow down and focus on accuracy before speed');
        } else if (data.overall_skill >= 0.8) {
            tips.push('Excellent accuracy! Try increasing your speed');
        }

        if (data.strongest_keys.length > 0) {
            tips.push(`Great job on: ${data.strongest_keys.slice(0, 3).map(k => `'${k}'`).join(', ')}`);
        }

        if (tips.length === 0) {
            tips.push('Keep practicing to see personalized tips!');
        }

        return tips;
    };

    // Format skill as percentage
    const formatSkill = (skill: number): string => {
        return `${Math.round(skill * 100)}%`;
    };

    // Get color based on skill level (flat design, no gradients)
    const getSkillColor = (skill: number): string => {
        if (skill >= 0.75) return 'text-emerald-600';
        if (skill >= 0.5) return 'text-amber-500';
        return 'text-red-500';
    };

    const getSkillBgColor = (skill: number): string => {
        if (skill >= 0.75) return 'bg-emerald-50';
        if (skill >= 0.5) return 'bg-amber-50';
        return 'bg-red-50';
    };

    return (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-hidden shadow-2xl flex flex-col">
                {/* Header */}
                <div className="px-6 py-5 border-b border-slate-100 flex items-center justify-between bg-white">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-blue-50 rounded-xl flex items-center justify-center">
                            <Target className="w-5 h-5 text-blue-600" />
                        </div>
                        <div>
                            <h2 className="text-xl font-bold text-slate-900">Skill Analysis</h2>
                            <p className="text-sm text-slate-500">ML-powered typing insights</p>
                        </div>
                    </div>
                    <button
                        onClick={onClose}
                        className="w-10 h-10 rounded-xl bg-slate-100 hover:bg-slate-200 flex items-center justify-center transition-colors"
                    >
                        <X className="w-5 h-5 text-slate-600" />
                    </button>
                </div>

                {/* Content */}
                <div className="flex-1 overflow-y-auto p-6">
                    {loading ? (
                        <div className="flex items-center justify-center py-20">
                            <div className="text-center">
                                <div className="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mx-auto mb-4"></div>
                                <p className="text-slate-500">Loading skill analysis...</p>
                            </div>
                        </div>
                    ) : error ? (
                        <div className="flex items-center justify-center py-20">
                            <div className="text-center max-w-md">
                                <AlertTriangle className="w-12 h-12 text-amber-500 mx-auto mb-4" />
                                <p className="text-slate-600">{error}</p>
                            </div>
                        </div>
                    ) : skillData ? (
                        <div className="space-y-6">
                            {/* Top Stats Row */}
                            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                {/* Overall Skill */}
                                <div className={`p-6 rounded-xl border-2 border-slate-100 ${getSkillBgColor(skillData.overall_skill)}`}>
                                    <div className="flex items-center gap-3 mb-3">
                                        <Zap className={`w-5 h-5 ${getSkillColor(skillData.overall_skill)}`} />
                                        <span className="text-sm font-medium text-slate-600">Overall Skill</span>
                                    </div>
                                    <p className={`text-4xl font-bold ${getSkillColor(skillData.overall_skill)}`}>
                                        {formatSkill(skillData.overall_skill)}
                                    </p>
                                </div>

                                {/* Total Keystrokes */}
                                <div className="p-6 rounded-xl border-2 border-slate-100 bg-slate-50">
                                    <div className="flex items-center gap-3 mb-3">
                                        <Keyboard className="w-5 h-5 text-slate-500" />
                                        <span className="text-sm font-medium text-slate-600">Total Keystrokes</span>
                                    </div>
                                    <p className="text-4xl font-bold text-slate-900">
                                        {skillData.total_observations.toLocaleString()}
                                    </p>
                                </div>

                                {/* Keys Analyzed */}
                                <div className="p-6 rounded-xl border-2 border-slate-100 bg-blue-50">
                                    <div className="flex items-center gap-3 mb-3">
                                        <Target className="w-5 h-5 text-blue-500" />
                                        <span className="text-sm font-medium text-slate-600">Keys Analyzed</span>
                                    </div>
                                    <p className="text-4xl font-bold text-blue-600">
                                        {Object.keys(skillData.per_key_skills).length}
                                    </p>
                                </div>
                            </div>

                            {/* Keyboard Heatmap */}
                            <div className="p-6 rounded-xl border-2 border-slate-100 bg-white">
                                <h3 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
                                    <Keyboard className="w-5 h-5 text-slate-500" />
                                    Keyboard Proficiency
                                </h3>
                                <KeyboardHeatmap perKeySkills={skillData.per_key_skills} />
                            </div>

                            {/* Weakest/Strongest Keys */}
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {/* Weakest Keys */}
                                <div className="p-6 rounded-xl border-2 border-red-100 bg-red-50">
                                    <h3 className="text-lg font-bold text-red-700 mb-4 flex items-center gap-2">
                                        <TrendingDown className="w-5 h-5" />
                                        Needs Improvement
                                    </h3>
                                    {skillData.weakest_keys.length > 0 ? (
                                        <div className="space-y-2">
                                            {skillData.weakest_keys.slice(0, 5).map((key) => {
                                                const keyData = skillData.per_key_skills[key];
                                                return (
                                                    <div key={key} className="flex items-center justify-between bg-white rounded-lg px-4 py-3 border border-red-100">
                                                        <span className="font-mono text-lg font-bold text-red-600">
                                                            {key === ' ' ? '␣' : key}
                                                        </span>
                                                        <div className="text-right">
                                                            <span className="text-sm font-bold text-red-600">
                                                                {keyData ? formatSkill(keyData.accuracy) : 'N/A'}
                                                            </span>
                                                            <span className="text-xs text-red-400 ml-1">accuracy</span>
                                                        </div>
                                                    </div>
                                                );
                                            })}
                                        </div>
                                    ) : (
                                        <p className="text-red-500 text-sm">Type more to see weak keys</p>
                                    )}
                                </div>

                                {/* Strongest Keys */}
                                <div className="p-6 rounded-xl border-2 border-emerald-100 bg-emerald-50">
                                    <h3 className="text-lg font-bold text-emerald-700 mb-4 flex items-center gap-2">
                                        <TrendingUp className="w-5 h-5" />
                                        Strong Points
                                    </h3>
                                    {skillData.strongest_keys.length > 0 ? (
                                        <div className="space-y-2">
                                            {skillData.strongest_keys.slice(0, 5).map((key) => {
                                                const keyData = skillData.per_key_skills[key];
                                                return (
                                                    <div key={key} className="flex items-center justify-between bg-white rounded-lg px-4 py-3 border border-emerald-100">
                                                        <span className="font-mono text-lg font-bold text-emerald-600">
                                                            {key === ' ' ? '␣' : key}
                                                        </span>
                                                        <div className="text-right">
                                                            <span className="text-sm font-bold text-emerald-600">
                                                                {keyData ? formatSkill(keyData.accuracy) : 'N/A'}
                                                            </span>
                                                            <span className="text-xs text-emerald-400 ml-1">accuracy</span>
                                                        </div>
                                                    </div>
                                                );
                                            })}
                                        </div>
                                    ) : (
                                        <p className="text-emerald-500 text-sm">Type more to see strong keys</p>
                                    )}
                                </div>
                            </div>

                            {/* Improvement Tips */}
                            <div className="p-6 rounded-xl border-2 border-amber-100 bg-amber-50">
                                <h3 className="text-lg font-bold text-amber-700 mb-4 flex items-center gap-2">
                                    <Lightbulb className="w-5 h-5" />
                                    Improvement Tips
                                </h3>
                                <ul className="space-y-2">
                                    {generateTips(skillData).map((tip, index) => (
                                        <li key={index} className="flex items-start gap-3 text-slate-700">
                                            <span className="w-6 h-6 rounded-full bg-amber-200 text-amber-700 flex items-center justify-center text-sm font-bold shrink-0">
                                                {index + 1}
                                            </span>
                                            <span>{tip}</span>
                                        </li>
                                    ))}
                                </ul>
                            </div>

                            {/* Hardest Bigrams (if any) */}
                            {skillData.hardest_bigrams.length > 0 && (
                                <div className="p-6 rounded-xl border-2 border-purple-100 bg-purple-50">
                                    <h3 className="text-lg font-bold text-purple-700 mb-4 flex items-center gap-2">
                                        <Clock className="w-5 h-5" />
                                        Difficult Transitions
                                    </h3>
                                    <div className="flex flex-wrap gap-2">
                                        {skillData.hardest_bigrams.map((bigram, index) => (
                                            <span
                                                key={index}
                                                className="px-4 py-2 bg-white border border-purple-200 rounded-lg font-mono text-purple-700 font-bold"
                                            >
                                                {bigram}
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>
                    ) : null}
                </div>

                {/* Footer */}
                <div className="px-6 py-4 border-t border-slate-100 bg-slate-50">
                    <button
                        onClick={onClose}
                        className="w-full py-3 bg-slate-900 hover:bg-slate-800 text-white rounded-xl font-bold transition-colors"
                    >
                        Close Dashboard
                    </button>
                </div>
            </div>
        </div>
    );
}
