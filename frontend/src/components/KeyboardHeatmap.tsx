import type { KeySkillDetail } from '../services/apiClient';

interface KeyboardHeatmapProps {
    perKeySkills: Record<string, KeySkillDetail>;
}

// QWERTY keyboard layout
const KEYBOARD_ROWS = [
    ['q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'],
    ['a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l'],
    ['z', 'x', 'c', 'v', 'b', 'n', 'm'],
];

export default function KeyboardHeatmap({ perKeySkills }: KeyboardHeatmapProps) {
    // Get color based on skill level (flat colors, no gradient)
    const getKeyColor = (key: string): string => {
        const lowerKey = key.toLowerCase();
        const skillData = perKeySkills[lowerKey] || perKeySkills[key];

        if (!skillData) {
            return 'bg-slate-100 text-slate-400 border-slate-200';
        }

        const accuracy = skillData.accuracy;

        if (accuracy >= 0.85) {
            return 'bg-emerald-100 text-emerald-700 border-emerald-300';
        } else if (accuracy >= 0.7) {
            return 'bg-emerald-50 text-emerald-600 border-emerald-200';
        } else if (accuracy >= 0.5) {
            return 'bg-amber-100 text-amber-700 border-amber-300';
        } else if (accuracy >= 0.3) {
            return 'bg-orange-100 text-orange-700 border-orange-300';
        } else {
            return 'bg-red-100 text-red-700 border-red-300';
        }
    };

    // Get tooltip info
    const getKeyInfo = (key: string): { accuracy: string; observations: number } | null => {
        const lowerKey = key.toLowerCase();
        const skillData = perKeySkills[lowerKey] || perKeySkills[key];

        if (!skillData) return null;

        return {
            accuracy: `${Math.round(skillData.accuracy * 100)}%`,
            observations: skillData.observations,
        };
    };

    return (
        <div className="flex flex-col items-center gap-2">
            {/* Color Legend */}
            <div className="flex items-center gap-4 mb-4 text-sm">
                <div className="flex items-center gap-1">
                    <div className="w-4 h-4 rounded bg-red-100 border border-red-300"></div>
                    <span className="text-slate-500">Weak</span>
                </div>
                <div className="flex items-center gap-1">
                    <div className="w-4 h-4 rounded bg-amber-100 border border-amber-300"></div>
                    <span className="text-slate-500">OK</span>
                </div>
                <div className="flex items-center gap-1">
                    <div className="w-4 h-4 rounded bg-emerald-100 border border-emerald-300"></div>
                    <span className="text-slate-500">Strong</span>
                </div>
                <div className="flex items-center gap-1">
                    <div className="w-4 h-4 rounded bg-slate-100 border border-slate-200"></div>
                    <span className="text-slate-500">No data</span>
                </div>
            </div>

            {/* Keyboard Rows */}
            {KEYBOARD_ROWS.map((row, rowIndex) => (
                <div
                    key={rowIndex}
                    className="flex gap-1.5"
                    style={{ marginLeft: rowIndex === 1 ? '1.5rem' : rowIndex === 2 ? '3rem' : 0 }}
                >
                    {row.map((key) => {
                        const keyInfo = getKeyInfo(key);
                        return (
                            <div
                                key={key}
                                className={`
                                    w-10 h-10 md:w-12 md:h-12 
                                    flex items-center justify-center 
                                    rounded-lg border-2 
                                    font-mono font-bold text-base md:text-lg
                                    cursor-default
                                    transition-all duration-200 
                                    hover:scale-110 hover:shadow-md
                                    relative group
                                    ${getKeyColor(key)}
                                `}
                            >
                                {key.toUpperCase()}

                                {/* Tooltip */}
                                {keyInfo && (
                                    <div className="absolute -top-14 left-1/2 -translate-x-1/2 bg-slate-900 text-white px-3 py-2 rounded-lg text-xs opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-10">
                                        <div className="font-bold">{keyInfo.accuracy} accuracy</div>
                                        <div className="text-slate-300">{keyInfo.observations} keystrokes</div>
                                        <div className="absolute bottom-0 left-1/2 -translate-x-1/2 translate-y-1/2 rotate-45 w-2 h-2 bg-slate-900"></div>
                                    </div>
                                )}
                            </div>
                        );
                    })}
                </div>
            ))}

            {/* Space bar */}
            <div className="mt-2">
                <div
                    className={`
                        w-48 md:w-64 h-10 md:h-12
                        flex items-center justify-center 
                        rounded-lg border-2 
                        font-mono font-bold text-sm
                        cursor-default
                        transition-all duration-200 
                        hover:scale-105 hover:shadow-md
                        relative group
                        ${getKeyColor(' ')}
                    `}
                >
                    SPACE

                    {/* Space tooltip */}
                    {getKeyInfo(' ') && (
                        <div className="absolute -top-14 left-1/2 -translate-x-1/2 bg-slate-900 text-white px-3 py-2 rounded-lg text-xs opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-10">
                            <div className="font-bold">{getKeyInfo(' ')?.accuracy} accuracy</div>
                            <div className="text-slate-300">{getKeyInfo(' ')?.observations} keystrokes</div>
                            <div className="absolute bottom-0 left-1/2 -translate-x-1/2 translate-y-1/2 rotate-45 w-2 h-2 bg-slate-900"></div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
