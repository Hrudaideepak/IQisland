import * as admin from 'firebase-admin';

/**
 * Persists per-user island state (node unlocks, current position, stats).
 * Kept server-side for consistency; clients read their own document only
 * (enforced by firestore.rules).
 */

export interface IslandState {
    unlockedNodes: string[];
    currentNodeId: string | null;
    stats: { hunger: number; energy: number; sanity: number };
}

export async function loadIslandState(uid: string): Promise<IslandState | null> {
    const doc = await admin.firestore()
        .collection('islands').doc(uid).get();
    return doc.exists ? (doc.data() as IslandState) : null;
}

export async function saveIslandState(
    uid: string, state: IslandState
): Promise<void> {
    await admin.firestore().collection('islands').doc(uid).set(
        { ...state, updatedAt: admin.firestore.FieldValue.serverTimestamp() },
        { merge: true }
    );
}
