import * as admin from 'firebase-admin';
import * as functions from 'firebase-functions';

/**
 * Grants puzzle rewards to a user. All reward math happens here, server-side,
 * so a tampered client cannot award itself items.
 */
export async function grantReward(
    uid: string,
    puzzleId: string,
    reward: Record<string, number>
): Promise<void> {
    const db = admin.firestore();
    const progressRef = db.collection('users').doc(uid)
        .collection('progress').doc('state');
    const solvedRef = db.collection('users').doc(uid)
        .collection('solved').doc(puzzleId);

    await db.runTransaction(async (txn) => {
        // Idempotency: a puzzle pays out exactly once.
        const solved = await txn.get(solvedRef);
        if (solved.exists) {
            throw new functions.https.HttpsError(
                'already-exists',
                `Puzzle ${puzzleId} was already solved by this user.`
            );
        }

        const progressSnap = await txn.get(progressRef);
        const current: Record<string, number> =
            (progressSnap.data()?.inventory as Record<string, number>) ?? {};

        const updated = { ...current };
        for (const [item, amount] of Object.entries(reward)) {
            updated[item] = (updated[item] ?? 0) + amount;
        }

        txn.set(progressRef, {
            inventory: updated,
            updatedAt: admin.firestore.FieldValue.serverTimestamp(),
        }, { merge: true });
        txn.set(solvedRef, {
            solvedAt: admin.firestore.FieldValue.serverTimestamp(),
        });
    });
}
