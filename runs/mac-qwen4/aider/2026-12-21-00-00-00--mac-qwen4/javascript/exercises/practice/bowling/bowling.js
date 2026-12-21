//
// This is only a SKELETON file for the 'Bowling' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

const PINS_PER_FRAME = 10;
const FRAMES = 10;
// Ten frames plus up to two fill balls in the tenth frame.
const MAX_ROLLS = FRAMES + 10;

export class Bowling {
  #rolls = [];

  roll(pins) {
    if (!Number.isInteger(pins) || pins < 0 || pins > PINS_PER_FRAME) {
      throw new RangeError(
        `Pins knocked down must be an integer between 0 and ${PINS_PER_FRAME}.`
      );
    }

    if (this.#rolls.length >= MAX_ROLLS) {
      throw new Error('Cannot roll: the game is already complete.');
    }

    const { frame, start } = this.#currentFrame();

    // Fill balls in the tenth frame reset the pins, so no frame limit applies there.
    if (
      frame < FRAMES - 1 &&
      this.#rolls.length > start &&
      this.#rolls[start] + pins > PINS_PER_FRAME
    ) {
      throw new Error(
        `Cannot knock down ${pins} pins: only ${PINS_PER_FRAME - this.#rolls[start]} pins are left in the frame.`
      );
    }

    this.#rolls.push(pins);
  }

  score() {
    if (this.#rolls.length < MAX_ROLLS) {
      throw new Error('Cannot score an incomplete game.');
    }

    let total = 0;
    let roll = 0;

    for (let frame = 0; frame < FRAMES; frame++) {
      if (this.#rolls[roll] === PINS_PER_FRAME) {
        // Strike: 10 plus the next two rolls.
        total += PINS_PER_FRAME + this.#rolls[roll + 1] + this.#rolls[roll + 2];
        roll += 1;
      } else {
        // Open frame or spare: the pins of this frame plus the next roll for a spare.
        total += this.#rolls[roll] + this.#rolls[roll + 1];
        roll += 2;
      }
    }

    return total;
  }

  #currentFrame() {
    let start = 0;
    let frame = 0;

    for (; frame < FRAMES; frame++) {
      start += this.#rolls[start] === PINS_PER_FRAME ? 1 : 2;
    }

    return { frame, start };
  }
}
