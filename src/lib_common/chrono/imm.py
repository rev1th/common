import datetime as dtm
from pydantic.dataclasses import dataclass
import pandas as pd


def _imm_of_quarter(q: int) -> dtm.date:
    """IMM date (3rd Wednesday of Mar/Jun/Sep/Dec) of quarter index."""
    year = q // 4
    month = 3 * (q % 4 + 1) # ceil
    first_dt = dtm.date(year, month, 1)
    first_wed_day = (2 - first_dt.weekday()) % 7
    return first_dt + dtm.timedelta(days=first_wed_day + 14)


def shift_imm(date: dtm.date, n: int) -> dtm.date:
    """
    n > 0: n-th IMM date strictly after date (1 -> next IMM).
    n < 0: |n|-th IMM date strictly before date (-1 -> previous IMM).
    n = 0: first IMM date on or after date.
    """
    q_idx = date.year * 4 + (date.month - 1) // 3
    imm = _imm_of_quarter(q_idx)
    if n > 0:
        q_0 = (q_idx - 1) if date < imm else q_idx
    else: # n <= 0
        q_0 = (q_idx + 1) if date > imm else q_idx
    return _imm_of_quarter(q_0 + n)


@dataclass
class IMMOffset:
    """Date offset moving n IMM dates (same as pandas offsets)."""
    n: int = 1

    def _apply(self, other) -> pd.Timestamp:
        ts = pd.Timestamp(other)
        target = shift_imm(ts.date(), self.n)
        # keeps any time of day / timezone of the input
        return ts.normalize() + pd.Timedelta(days=(target - ts.date()).days)

    def __radd__(self, other):
        return self._apply(other)

    def __add__(self, other):
        return self._apply(other)

    def __hash__(self):
        return hash(('IMM', self.n))

    def __repr__(self):
        return f'<{self.n} * IMM>'
