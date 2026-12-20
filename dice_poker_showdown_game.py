"""Dice Poker Showdown - five-dice poker hand ranking vs AI opponents.

Roll, hold/reroll strategy for AI players, full hand ranking from high card
to five of a kind, chips, rounds and a leaderboard. Stdlib only, seeded demo.
"""
import random
from collections import Counter
from dataclasses import dataclass, field

HAND_NAMES = ["High Card", "One Pair", "Two Pair", "Three of a Kind",
              "Straight", "Full House", "Four of a Kind", "Five of a Kind"]


def evaluate(dice):
    """Return (category, tiebreak tuple) - higher is better."""
    counts = Counter(dice)
    groups = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    freq = sorted(counts.values(), reverse=True)
    uniq = sorted(set(dice))
    is_straight = len(uniq) == 5 and uniq[-1] - uniq[0] == 4
    tiebreak = tuple(v for v, _ in groups)
    if freq == [5]:
        cat = 7
    elif freq == [4, 1]:
        cat = 6
    elif freq == [3, 2]:
        cat = 5
    elif is_straight:
        cat = 4
        tiebreak = (uniq[-1],)
    elif freq == [3, 1, 1]:
        cat = 3
    elif freq == [2, 2, 1]:
        cat = 2
    elif freq == [2, 1, 1, 1]:
        cat = 1
    else:
        cat = 0
        tiebreak = tuple(sorted(dice, reverse=True))
    return cat, tiebreak


def hand_name(dice):
    return HAND_NAMES[evaluate(dice)[0]]


def show(dice):
    faces = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}
    return " ".join(faces[d] for d in sorted(dice, reverse=True)) + f"  {sorted(dice, reverse=True)}"


@dataclass
class Player:
    name: str
    style: str  # cautious / balanced / gambler
    chips: int = 1000
    dice: list = field(default_factory=list)
    wins: int = 0
    best_hand: str = "-"

    def choose_holds(self):
        """AI hold strategy based on current hand and personality."""
        counts = Counter(self.dice)
        cat, _ = evaluate(self.dice)
        if cat >= 4:
            return [True] * 5  # keep made hands
        # keep pairs/triples, reroll kickers
        keep_values = {v for v, c in counts.items() if c >= 2}
        if keep_values:
            return [d in keep_values for d in self.dice]
        # chase a straight if 4 distinct consecutive-ish values
        uniq = sorted(set(self.dice))
        for lo in (1, 2):
            window = set(range(lo, lo + 5))
            if len(window & set(uniq)) == 4 and self.style != "cautious":
                held, used = [], set()
                for d in self.dice:
                    if d in window and d not in used:
                        held.append(True); used.add(d)
                    else:
                        held.append(False)
                return held
        # otherwise keep high dice (gamblers keep only 6s)
        threshold = 5 if self.style == "cautious" else 6
        return [d >= threshold for d in self.dice]

    def take_turn(self, rng):
        self.dice = [rng.randint(1, 6) for _ in range(5)]
        rolls = [list(self.dice)]
        for _ in range(2):  # two rerolls
            holds = self.choose_holds()
            if all(holds):
                break
            self.dice = [d if h else rng.randint(1, 6) for d, h in zip(self.dice, holds)]
            rolls.append(list(self.dice))
        return rolls


class Showdown:
    def __init__(self, seed=21, rounds=8):
        self.rng = random.Random(seed)
        self.rounds = rounds
        self.players = [Player("Shabd (You)", "balanced"),
                        Player("Nova AI", "cautious"),
                        Player("Blaze AI", "gambler"),
                        Player("Echo AI", "balanced")]
        self.pot_history = []

    def play_round(self, number):
        ante = 25
        pot = 0
        print(f"\n--- Round {number} (ante {ante}) ---")
        active = [p for p in self.players if p.chips >= ante]
        for p in active:
            p.chips -= ante
            pot += ante
        for p in active:
            rolls = p.take_turn(self.rng)
            print(f"{p.name:14s} [{p.style:8s}] rolled {' -> '.join(str(sorted(r, reverse=True)) for r in rolls)}")
            print(f"{'':14s} final {show(p.dice)}  {hand_name(p.dice)}")
            if evaluate(p.dice)[0] > HAND_NAMES.index(p.best_hand) if p.best_hand != "-" else True:
                p.best_hand = hand_name(p.dice)
        ranked = sorted(active, key=lambda p: evaluate(p.dice), reverse=True)
        top = evaluate(ranked[0].dice)
        winners = [p for p in ranked if evaluate(p.dice) == top]
        share = pot // len(winners)
        for w in winners:
            w.chips += share
            w.wins += 1
        self.pot_history.append(pot)
        names = ", ".join(w.name for w in winners)
        print(f"Winner: {names} with {hand_name(ranked[0].dice)} - takes {share} chips (pot {pot})")
        return winners

    def leaderboard(self):
        print("\n=== LEADERBOARD ===")
        for i, p in enumerate(sorted(self.players, key=lambda p: p.chips, reverse=True), 1):
            print(f"{i}. {p.name:14s} chips={p.chips:5d} wins={p.wins} best={p.best_hand}")

    def run(self):
        print("=== DICE POKER SHOWDOWN ===")
        print("Hand rankings (low->high):", " < ".join(HAND_NAMES))
        for r in range(1, self.rounds + 1):
            self.play_round(r)
        self.leaderboard()
        champ = max(self.players, key=lambda p: p.chips)
        print(f"\nChampion: {champ.name} with {champ.chips} chips")


def hand_probability_demo(rng, trials=20000):
    counts = Counter()
    for _ in range(trials):
        counts[evaluate([rng.randint(1, 6) for _ in range(5)])[0]] += 1
    print(f"\nSingle-roll hand frequencies ({trials} trials):")
    for cat in range(7, -1, -1):
        print(f"  {HAND_NAMES[cat]:18s} {100*counts[cat]/trials:5.2f}%")


def main():
    game = Showdown(seed=99, rounds=6)
    game.run()
    hand_probability_demo(random.Random(1))


if __name__ == "__main__":
    main()
