import { useState, useEffect, useCallback, useRef } from 'react';
import { api } from '../services/apiClient';
import type { KeystrokeData } from '../services/apiClient';


interface UseKeystrokeCaptureProps {
    userId: string;
    exerciseText: string;
    batchSize?: number;
    onBatchSent?: (count: number) => void;
    isPaused?: boolean;
}

interface KeystrokeCaptureState {
    currentPosition: number;
    keystrokes: KeystrokeData[];
    correctCount: number;
    errorCount: number;
    isComplete: boolean;
    sessionId: string;
    startTime: number | null;
    lastKeystrokeTime: number | null;
}

export function useKeystrokeCapture({
    userId,
    exerciseText,
    batchSize = 20,
    onBatchSent,
    isPaused = false,
}: UseKeystrokeCaptureProps) {
    const [state, setState] = useState<KeystrokeCaptureState>({
        currentPosition: 0,
        keystrokes: [],
        correctCount: 0,
        errorCount: 0,
        isComplete: false,
        sessionId: `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        startTime: null,
        lastKeystrokeTime: null,
    });

    const pendingKeystrokes = useRef<KeystrokeData[]>([]);
    const isSending = useRef(false);

    // Send batch of keystrokes to backend
    const sendBatch = useCallback(async () => {
        if (pendingKeystrokes.current.length === 0 || isSending.current) return;

        isSending.current = true;
        const batch = [...pendingKeystrokes.current];
        pendingKeystrokes.current = [];

        try {
            await api.submitKeystrokes(state.sessionId, userId, batch);
            onBatchSent?.(batch.length);
        } catch (error) {
            console.error('Failed to send keystroke batch:', error);
            // Re-add failed keystrokes to pending
            pendingKeystrokes.current = [...batch, ...pendingKeystrokes.current];
        } finally {
            isSending.current = false;
        }
    }, [state.sessionId, userId, onBatchSent]);

    // Handle keydown
    const handleKeyDown = useCallback((event: KeyboardEvent) => {
        // Ignore if paused or complete
        if (state.isComplete || isPaused) return;

        // Ignore modifier keys
        if (event.ctrlKey || event.altKey || event.metaKey) return;

        const now = Date.now();

        // Handle Backspace
        if (event.key === 'Backspace') {
            if (state.currentPosition > 0) {
                setState(prev => {
                    const lastKeystroke = prev.keystrokes[prev.keystrokes.length - 1];
                    const wasCorrect = lastKeystroke?.correct ?? false;

                    return {
                        ...prev,
                        currentPosition: prev.currentPosition - 1,
                        keystrokes: prev.keystrokes.slice(0, -1),
                        correctCount: prev.correctCount - (wasCorrect ? 1 : 0),
                        errorCount: prev.errorCount - (wasCorrect ? 0 : 1),
                        // We do NOT revert lastKeystrokeTime or startTime to maintain WPM accuracy relative to wall time
                    };
                });

                // Optional: We could remove from pendingKeystrokes if we wanted to prevent 'bad' data from hitting the backend,
                // but for ML purposes, strictly speaking, we might want to log the error. 
                // However, for this MVP, we'll keep it simple and just allow the UI correction.
                // If we really wanted to support "undo" for the backend, we'd need a more complex sync protocol.
                // For now, the backend will receive the "mistake" keystroke, but the frontend "state" will forget it.
                // This is acceptable for a basic "functional" backspace.
            }
            return;
        }

        const expectedChar = exerciseText[state.currentPosition];
        const typedChar = event.key;

        // Only process single characters (ignore Enter, Tab, etc.)
        if (typedChar.length !== 1) return;

        const isCorrect = typedChar === expectedChar;
        const latency = state.lastKeystrokeTime ? now - state.lastKeystrokeTime : 0;

        // Calculate word position
        const textBeforeCursor = exerciseText.substring(0, state.currentPosition);
        const currentWordStart = textBeforeCursor.lastIndexOf(' ') + 1;
        const currentWordEnd = exerciseText.indexOf(' ', state.currentPosition);
        const wordLength = (currentWordEnd === -1 ? exerciseText.length : currentWordEnd) - currentWordStart;
        const positionInWord = state.currentPosition - currentWordStart;

        const keystroke: KeystrokeData = {
            timestamp: now,
            expected_char: expectedChar,
            typed_char: typedChar,
            inter_key_latency: latency,
            position_in_word: positionInWord,
            word_length: wordLength,
            correct: isCorrect,
        };

        pendingKeystrokes.current.push(keystroke);

        // Update state
        setState(prev => ({
            ...prev,
            currentPosition: prev.currentPosition + 1,
            keystrokes: [...prev.keystrokes, keystroke],
            correctCount: prev.correctCount + (isCorrect ? 1 : 0),
            errorCount: prev.errorCount + (isCorrect ? 0 : 1),
            isComplete: prev.currentPosition + 1 >= exerciseText.length,
            startTime: prev.startTime || now,
            lastKeystrokeTime: now,
        }));

        // Send batch if threshold reached
        if (pendingKeystrokes.current.length >= batchSize) {
            sendBatch();
        }
    }, [exerciseText, state.currentPosition, state.isComplete, state.lastKeystrokeTime, batchSize, sendBatch, isPaused]);

    // Attach keyboard listener
    useEffect(() => {
        window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [handleKeyDown]);

    // Send remaining keystrokes on completion
    useEffect(() => {
        if (state.isComplete && pendingKeystrokes.current.length > 0) {
            sendBatch();
        }
    }, [state.isComplete, sendBatch]);

    // Calculate stats
    const stats = {
        accuracy: state.keystrokes.length > 0
            ? (state.correctCount / state.keystrokes.length) * 100
            : 100, // Default to 100% if no keystrokes
        wpm: state.startTime && state.lastKeystrokeTime && state.lastKeystrokeTime > state.startTime
            ? (state.keystrokes.length / 5) / ((state.lastKeystrokeTime - state.startTime) / 60000)
            : 0,
        progress: (state.currentPosition / exerciseText.length) * 100,
        totalKeystrokes: state.keystrokes.length,
        correctCount: state.correctCount,
        errorCount: state.errorCount,
        keystrokes: state.keystrokes,
    };


    // Reset function
    const reset = useCallback(() => {
        setState({
            currentPosition: 0,
            keystrokes: [],
            correctCount: 0,
            errorCount: 0,
            isComplete: false,
            sessionId: `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
            startTime: null,
            lastKeystrokeTime: null,
        });
        pendingKeystrokes.current = [];
    }, []);

    // End session
    const endSession = useCallback(async () => {
        await sendBatch(); // Send any pending keystrokes
        try {
            const result = await api.endSession(state.sessionId);
            return result;
        } catch (error) {
            console.error('Failed to end session:', error);
            throw error;
        }
    }, [sendBatch, state.sessionId]);

    return {
        currentPosition: state.currentPosition,
        isComplete: state.isComplete,
        sessionId: state.sessionId,
        stats,
        reset,
        endSession,
        keystrokes: state.keystrokes,
    };
}
