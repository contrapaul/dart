// The pure slow-time state machine: is the wheel held, and what fraction of
// real time the sim runs at. No DOM, no three.js: the page reads the input
// once per step, hands the flag here, and asks for the fraction every frame
// (the audio engine multiplies its rates by it). The release edge is what
// the wheel's select rides on; it is latched once, here, and cleared by
// takeRelease (the wheel's own selection is a later card).

export class WheelTime {
  private heldNow = false;
  private releasePending = false;
  /** Cancelled while Q was down: ignore the key until it is let go. */
  private cancelled = false;

  /** fraction of real time the sim runs at while held (0.25 = four times slower). */
  constructor(private readonly wheelFraction: number) {}

  get held(): boolean {
    return this.heldNow;
  }

  /** Sim-time multiplier: the wheel's fraction while held, else full speed. */
  fraction(): number {
    return this.heldNow ? this.wheelFraction : 1;
  }

  /** Call once per fixed step with the input's current held state. */
  update(held: boolean): void {
    if (this.cancelled) {
      if (!held) this.cancelled = false;
      return;
    }
    if (this.heldNow && !held) {
      // The release edge: the wheel selects on this.
      this.releasePending = true;
    }
    this.heldNow = held;
  }

  /** R4 review: a digit pick or a pause closed the wheel while Q is still
   *  down. The hold ends now, with no release edge (nothing to select), and
   *  Q is ignored until it is let go. */
  cancel(): void {
    if (!this.heldNow) return;
    this.heldNow = false;
    this.releasePending = false;
    this.cancelled = true;
  }

  /** The release edge, once. True a single step after the hold ends. */
  takeRelease(): boolean {
    const r = this.releasePending;
    this.releasePending = false;
    return r;
  }
}
