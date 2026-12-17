"""Who holds what: a draw that anyone can repeat and nobody has to be asked about."""
from .curve import N
from .fragment import sha


def draw(season, work, roll, seats=N):
    """The keeper for each seat, in order. The lowest fingerprint takes the seat."""
    if not roll:
        raise ValueError("nobody is on the roll")
    seated = []
    for j in range(1, seats + 1):
        this_round = seated[(j - 1) // len(roll) * len(roll):]  # with few keepers, go round again
        free = [c for c in roll if c not in this_round]
        seated.append(min(free, key=lambda c: sha(season + work + bytes([j]) + c)))
    return seated
