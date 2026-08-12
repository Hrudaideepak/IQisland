import * as admin from 'firebase-admin';
import * as functions from 'firebase-functions';

/** Ensure a fresh user has the default progress document. */
export const createUserProfile = functions.https.onCall(async (_data, context) => {
    if (!context.auth) {
        throw new functions.https.HttpsError(
            'unauthenticated', 'Sign-in is required.'
        );
    }
    const uid = context.auth.uid;
    const ref = admin.firestore().collection('users').doc(uid);
    const snap = await ref.get();
    if (!snap.exists) {
        await ref.set({
            createdAt: admin.firestore.FieldValue.serverTimestamp(),
        });
        await ref.collection('progress').doc('state').set({
            inventory: {},
            updatedAt: admin.firestore.FieldValue.serverTimestamp(),
        });
    }
    return { created: !snap.exists };
});
