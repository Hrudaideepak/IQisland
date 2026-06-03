import * as functions from 'firebase-functions';

export const verifySolution = functions.https.onCall((data, context) => {
    const puzzleId = data.puzzleId;
    const userSolution = data.userSolution;

    // Server-side validation logic here
    console.log(`Verifying puzzle ${puzzleId}`);

    return {
        success: true,
        reward: { wood: 5, energy: 10 }
    };
});
