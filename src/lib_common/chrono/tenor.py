from pydantic.dataclasses import dataclass
import datetime as dtm
from pandas.tseries.offsets import DateOffset, MonthEnd, QuarterEnd, YearEnd, MonthBegin

from .bconvention import BDayConvention, get_offset
from .imm import IMMOffset
from .calendar import CalendarID
from .roll import RollConventionType, get_date_fn as get_roll_date_fn

SEP = '|'
def parse_code(str_int: str) -> tuple[int, str]:
    """Separates alphabet characters at the end of the string from the integer prefix."""
    assert len(str_int) >= 2, ValueError(f'Invalid input {str_int}')
    ci = len(str_int) - 1
    while ci >= 0 and str_int[ci].isalpha():
        ci -= 1
    return int(str_int[:ci+1]), str_int[ci+1:]

def is_eom(date: dtm.date, calendar: CalendarID | str | None):
    next_day = get_offset(1, calendar).rollforward(date)
    return next_day.month != date.month

def load_tenor(arg: str | tuple[str, str]):
    if isinstance(arg, tuple):
        assert len(arg) == 2, ValueError(f'Expect tuple of size 2 {arg}')
        full_code, calendar = arg
    else:
        full_code, calendar = arg, None
    num, code = parse_code(full_code)
    match code.lower():
        case 'b':
            return get_offset(num, calendar)
        case 'y':
            return DateOffset(years=num)
        case 'm':
            # rolls back to month end e.g. 31-Jan-2024 + 1m = 29-Feb-2024
            return DateOffset(months=num)
        case 'w':
            return DateOffset(weeks=num)
        case 'd':
            return DateOffset(days=num)
        case 'imm':
            return IMMOffset(num)
        case 'mb':
            return MonthBegin(n=num)
        case 'me':
            return MonthEnd(n=num)
        case 'qe':
            return QuarterEnd(n=num)
        case 'ye':
            return YearEnd(n=num)
        case _:
            raise RuntimeError(f'Cannot parse tenor {code}')


@dataclass(config=dict(arbitrary_types_allowed = True))
class Tenor:
    code: str | tuple[str, str]
    _offsets: list[DateOffset | IMMOffset] = None
    
    def __post_init__(self):
        if not self._offsets:
            self._offsets = [load_tenor(self.code)]
    
    def __add__(self, new):
        return Tenor(f"{self.code}+{new.code}", self._offsets + new._offsets)
    
    @classmethod
    def bday(cls, n: int = 0, calendar: CalendarID | str = None):
        return cls(f'{n}b', [get_offset(n, calendar)])
    
    def is_month_multiple(self):
        for offset in self._offsets:
            if getattr(offset, 'months', 0) == 0 and getattr(offset, 'years', 0) == 0:
                return False
        return True
    
    def is_day_multiple(self):
        for offset in self._offsets:
            if getattr(offset, 'days', 0) == 0 and getattr(offset, 'weeks', 0) == 0:
                return False
        return True
    
    def get_date(self, date: dtm.date | None = None) -> dtm.date:
        res = date
        for offset in self._offsets:
            res = res + offset
        return res.date()
    
    def get_bdate(
        self, date: dtm.date, 
        bd_convention: BDayConvention | None, 
        roll_convention: RollConventionType | None = None
    ) -> dtm.date:
        date_simple = self.get_date(date)
        if roll_convention is None:
            date_rolled = date_simple
        else:
            roll_convention_v = self._make_valid_roll(roll_convention, date, bd_convention)
            date_rolled = get_roll_date_fn(roll_convention_v)(self.get_date(date))
        return BDayConvention.get_date_fn(bd_convention)(date_rolled)
    
    def _make_valid_roll(
        self, roll_convention: RollConventionType,
        date: dtm.date, bd_convention: BDayConvention
    ):
        if roll_convention == RollConventionType.EndOfMonth:
            if not (self.is_month_multiple() and is_eom(date, bd_convention.calendar)):
                return None
        return roll_convention
    
    # Generates schedule with Tenor for [from_date, to_date]
    def generate_series(
        self, from_date: dtm.date, to_date: dtm.date,
        step_backward: bool = False,
        bd_convention: BDayConvention | None = None,
        roll_convention: RollConventionType | None = None,
        extend_last: bool = False, inclusive: bool = False,
    ) -> list[dtm.date]:
        get_bdate_fn = BDayConvention.get_date_fn(bd_convention)
        schedule = []
        if step_backward:
            roll_convention_v = self._make_valid_roll(roll_convention, to_date, bd_convention)
            roll_date_fn = get_roll_date_fn(roll_convention_v)
            while date_i > from_date:
                bdate_i = get_bdate_fn(date_i)
                # ensure still within period after adjustment
                if bdate_i > from_date:
                    schedule.append(bdate_i)
                    date_i = roll_date_fn(self.get_date(date_i))
                    # move prior to adjusted
                    while date_i >= bdate_i:
                        date_i = self.get_date(date_i)
                else:
                    break
            if extend_last or (inclusive and date_i >= from_date):
                # extend last step to at or below bound
                bdate_i = get_bdate_fn(date_i)
                schedule.append(bdate_i)
            schedule.reverse()
        else:
            roll_convention_v = self._make_valid_roll(roll_convention, from_date, bd_convention)
            roll_date_fn = get_roll_date_fn(roll_convention_v)
            date_i = from_date
            while date_i < to_date:
                bdate_i = get_bdate_fn(date_i)
                if bdate_i < to_date:
                    schedule.append(bdate_i)
                    date_i = roll_date_fn(self.get_date(date_i))
                    while date_i <= bdate_i:
                        date_i = self.get_date(date_i)
                else:
                    break
            if extend_last or (inclusive and date_i <= to_date):
                bdate_i = get_bdate_fn(date_i)
                schedule.append(bdate_i)
        return schedule

