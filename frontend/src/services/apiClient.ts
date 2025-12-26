import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Auth interceptor - automatically attach JWT token to requests
apiClient.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('auth_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Types
export interface Exercise {
    id: string;
    text: string;
    difficulty_level: string;
    word_count: number;
    char_count: number;
}

export interface User {
    id: string;
    email: string;
    username: string;
    total_sessions: number;
    all_time_accuracy: number;
    all_time_avg_wpm: number;
}

export interface KeystrokeData {
    timestamp: number;
    expected_char: string;
    typed_char: string;
    inter_key_latency: number;
    position_in_word: number;
    word_length: number;
    correct: boolean;
}

export interface SessionStats {
    session_id: string;
    total_keystrokes: number;
    accuracy: number;
    avg_latency_ms: number;
    estimated_wpm: number;
    duration_seconds: number;
}

export interface KeySkillDetail {
    skill: number;
    accuracy: number;
    observations: number;
    avg_latency_ms: number;
}

export interface SkillProfile {
    user_id: string;
    overall_skill: number;
    total_observations: number;
    per_key_skills: Record<string, KeySkillDetail>;
    weakest_keys: string[];
    strongest_keys: string[];
    hardest_bigrams: string[];
}

// API Functions
export const api = {
    // Exercises
    getRandomExercise: async (difficulty: 'easy' | 'medium' | 'hard' = 'medium'): Promise<Exercise> => {
        const response = await apiClient.get(`/api/exercises/random?difficulty=${difficulty}`);
        return response.data;
    },

    getAdaptiveExercise: async (userId: string, difficulty: 'easy' | 'medium' | 'hard' = 'medium'): Promise<Exercise> => {
        const response = await apiClient.get(`/api/exercises/adaptive?user_id=${userId}&difficulty=${difficulty}`);
        return response.data;
    },

    getExerciseStats: async () => {
        const response = await apiClient.get('/api/exercises/stats');
        return response.data;
    },

    seedExercises: async () => {
        const response = await apiClient.post('/api/exercises/seed');
        return response.data;
    },


    // Users
    createUser: async (email: string, username: string): Promise<User> => {
        const response = await apiClient.post('/api/users/create', { email, username });
        return response.data;
    },

    getUser: async (userId: string): Promise<User> => {
        const response = await apiClient.get(`/api/users/${userId}`);
        return response.data;
    },

    // Keystrokes
    submitKeystrokes: async (sessionId: string, userId: string, keystrokes: KeystrokeData[]) => {
        const response = await apiClient.post('/api/keystrokes/batch', {
            session_id: sessionId,
            user_id: userId,
            keystrokes,
        });
        return response.data;
    },

    getSessionStats: async (sessionId: string): Promise<SessionStats> => {
        const response = await apiClient.get(`/api/keystrokes/session/${sessionId}/stats`);
        return response.data;
    },

    endSession: async (sessionId: string) => {
        const response = await apiClient.post(`/api/keystrokes/session/${sessionId}/end`);
        return response.data;
    },

    getWeakestKeys: async (userId: string) => {
        const response = await apiClient.get(`/api/keystrokes/user/${userId}/weakest-keys`);
        return response.data;
    },

    getSkillProfile: async (userId: string): Promise<SkillProfile> => {
        const response = await apiClient.get(`/api/keystrokes/user/${userId}/skill-profile`);
        return response.data;
    },

    // Authentication
    register: async (email: string, username: string, password: string) => {
        const response = await apiClient.post('/api/auth/register', { email, username, password });
        return response.data;
    },

    login: async (email: string, password: string) => {
        const response = await apiClient.post('/api/auth/login', { email, password });
        return response.data;
    },

    // Health
    checkHealth: async () => {
        const response = await apiClient.get('/health');
        return response.data;
    },
};

export default api;
