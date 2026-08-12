import * as admin from 'firebase-admin';
import * as functions from 'firebase-functions';
import { verifyPuzzleSolution } from './puzzles';
import { grantReward } from './rewards';

admin.initializeApp();

interface VerifySolutionRequest {
    puzzleId?: unknown;
    userSolution?: unknown;
}

/**
 * Validates a submitted puzzle solution against the server-side puzzle
 * definition and grants the reward. Rewards are idempotent per puzzle —
 * solving the same puzzle twice pays out once (tracked in `solved/` docs).
 */
export const verifySolution = functions.https.onCall(
    async (data: VerifySolutionRequest, context) => {
        if (!context.auth) {
            throw new functions.https.HttpsError(
                'unauthenticated',
                'Sign-in is required to verify solutions.'
            );
        }

        const { puzzleId, userSolution } = data ?? {};
        if (typeof puzzleId !== 'string' || puzzleId.length === 0) {
            throw new functions.https.HttpsError(
                'invalid-argument',
                'puzzleId must be a non-empty string.'
            );
        }
        if (userSolution === undefined || userSolution === null) {
            throw new functions.https.HttpsError(
                'invalid-argument',
                'userSolution is required.'
            );
        }

        functions.logger.info('Verifying puzzle', {
            uid: context.auth.uid,
            puzzleId,
        });

        const { valid, reward } = await verifyPuzzleSolution(
            puzzleId, userSolution
        );
        if (!valid) {
            return { success: false };
        }

        await grantReward(context.auth.uid, puzzleId, reward ?? {});
        return { success: true, reward };
    }
);

export { createUserProfile } from './users';
