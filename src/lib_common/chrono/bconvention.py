from pydantic.dataclasses import dataclass
from enum import StrEnum
import datetime as dtm
from pandas.tseries.offsets import CustomBusinessDay, BusinessDay

from .calendar import CalendarContext, CalendarID

class BDayConventionType(StrEnum):
    Following = 'F'
    Preceding = 'P'
    ModifiedFollowing = 'MF'

def get_offset(num: int, calendar: CalendarID | None):
    if calendar is None:
        return BusinessDay(n=num)
    bdc = CalendarContext().get_bdc(calendar)
    return CustomBusinessDay(n=num, calendar=bdc)

def get_offset_date(
    convention_type: BDayConventionType,
    date: dtm.date, calendar: CalendarID = None
) -> dtm.date:
    offset = get_offset(1, calendar)
    match convention_type:
        case BDayConventionType.Following:
            return offset.rollforward(date).date()
        case BDayConventionType.Preceding:
            return offset.rollback(date).date()
        case BDayConventionType.ModifiedFollowing:
            date_f = offset.rollforward(date)
            # if rolling forward crosses into the next month, roll backward instead
            if date_f.month != date.month:
                return offset.rollback(date).date()
            return date_f.date()
        case _:
            raise NotImplementedError(f'BDayConvention: {convention_type}')

@dataclass
class BDayConvention:
    _type: BDayConventionType
    calendar: str | None = None

    def get_date(self, date: dtm.date) -> dtm.date:
        return get_offset_date(self._type, date, self.calendar)

    # Returns a date -> date callable, no-op when arg is None.
    @staticmethod
    def get_date_fn(bd_convention: 'BDayConvention | None'):
        return (lambda date: date) if bd_convention is None else bd_convention.get_date

