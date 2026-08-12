/** Unit tests for the server-side solution checker.
 *
 * Runs against the compiled output in lib/ (run `npm run build` first).
 * Uses only node:test + assert — no extra dev dependencies.
 */
const { test } = require('node:test');
const assert = require('node:assert');
const { checkSolution } = require('../lib/puzzles');

test('logic: exact grid match required', () => {
    const puzzle = { type: 'logic', solution: [[1, 0], [0, 1]] };
    assert.strictEqual(checkSolution(puzzle, [[1, 0], [0, 1]]), true);
    assert.strictEqual(checkSolution(puzzle, [[0, 0], [0, 0]]), false);
    assert.strictEqual(checkSolution(puzzle, [[1, 0]]), false);
});

test('memory: sequence equality', () => {
    const puzzle = { type: 'memory', sequence: ['red', 'blue'] };
    assert.strictEqual(checkSolution(puzzle, ['red', 'blue']), true);
    assert.strictEqual(checkSolution(puzzle, ['blue', 'red']), false);
});

test('word: case/whitespace-insensitive, multiple solutions', () => {
    const puzzle = { type: 'word', solutions: ['Beach', 'shore'] };
    assert.strictEqual(checkSolution(puzzle, ' BEACH '), true);
    assert.strictEqual(checkSolution(puzzle, 'shore'), true);
    assert.strictEqual(checkSolution(puzzle, 'beachs'), false);
    assert.strictEqual(checkSolution(puzzle, ''), false);
});

test('spatial: rotations match mod 360, including negatives', () => {
    const puzzle = {
        type: 'spatial',
        tiles: [{ solution_rotation: 90 }, { solution_rotation: 180 }],
    };
    assert.strictEqual(checkSolution(puzzle, [90, 180]), true);
    assert.strictEqual(checkSolution(puzzle, [450, -180]), true); // 450≡90, -180≡180
    assert.strictEqual(checkSolution(puzzle, [-270, 540]), true); // -270≡90, 540≡180
    assert.strictEqual(checkSolution(puzzle, [0, 180]), false);
    assert.strictEqual(checkSolution(puzzle, [90]), false); // wrong length
    assert.strictEqual(checkSolution(puzzle, 'not-an-array'), false);
});

test('spatial: missing tiles never validates', () => {
    assert.strictEqual(checkSolution({ type: 'spatial' }, []), false);
});

test('unknown puzzle type never validates', () => {
    assert.strictEqual(checkSolution({ type: 'quantum' }, null), false);
});
