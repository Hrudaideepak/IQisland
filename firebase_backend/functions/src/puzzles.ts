import * as admin from 'firebase-admin';

/**
 * Server-side puzzle solution checking.
 *
 * Puzzle definitions are stored in the `puzzles` Firestore collection
 * (read-only for clients — see firestore.rules). The client never sees the
 * solution unless it already solved the puzzle, so answers can't simply be
 * read out of the app data.
 */

export interface PuzzleDefinition {
    type: 'logic' | 'memory' | 'spatial' | 'word';
    solution?: unknown;
    sequence?: unknown[];
    tiles?: Array<{ solution_rotation: number }>;
    solutions?: string[];
    reward?: Record<string, number>;
}

async function loadPuzzle(puzzleId: string): Promise<PuzzleDefinition | null> {
    const doc = await admin.firestore()
        .collection('puzzles')
        .doc(puzzleId)
        .get();
    return doc.exists ? (doc.data() as PuzzleDefinition) : null;
}

/** Pure comparison, exported for unit tests. */
export function checkSolution(
    puzzle: PuzzleDefinition,
    userSolution: unknown
): boolean {
    switch (puzzle.type) {
        case 'logic':
        case 'memory':
            return JSON.stringify(puzzle.solution ?? puzzle.sequence) ===
                JSON.stringify(userSolution);
        case 'spatial': {
            if (!Array.isArray(userSolution) || !puzzle.tiles) return false;
            if (userSolution.length !== puzzle.tiles.length) return false;
            // Positive modulo: JS's % preserves the dividend's sign, so
            // -180 % 360 is -180 here but 180 in the Python game code.
            const norm = (deg: number): number =>
                ((deg % 360) + 360) % 360;
            return puzzle.tiles.every(
                (tile, i) =>
                    norm(Number(userSolution[i])) ===
                    norm(tile.solution_rotation)
            );
        }
        case 'word': {
            const answers = puzzle.solutions ?? [];
            const guess = String(userSolution ?? '').trim().toLowerCase();
            return answers.some((a) => a.trim().toLowerCase() === guess);
        }
        default:
            return false;
    }
}

export async function verifyPuzzleSolution(
    puzzleId: string,
    userSolution: unknown
): Promise<{ valid: boolean; reward: Record<string, number> | null }> {
    const puzzle = await loadPuzzle(puzzleId);
    if (!puzzle) {
        return { valid: false, reward: null };
    }
    const valid = checkSolution(puzzle, userSolution);
    return { valid, reward: valid ? puzzle.reward ?? {} : null };
}
