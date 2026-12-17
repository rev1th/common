from enum import StrEnum
import datetime as dtm
from pandas.tseries.offsets import MonthEnd

class RollConventionType(StrEnum):
    DayOfMonth = 'D'
    EndOfMonth = 'EOM'
    IMM = 'IMM'

def get_rolled_date(roll_type: RollConventionType, date: dtm.date) -> dtm.date:
    match roll_type:
        case RollConventionType.DayOfMonth:
            return date
        case RollConventionType.EndOfMonth:
            return (date + MonthEnd(0)).date()
        case RollConventionType.IMM:
            raise NotImplementedError('IMM roll not implemented')

# Returns a date -> date callable, no-op when arg is None.
def get_date_fn(roll_type: RollConventionType | None):
    if roll_type is None:
        return (lambda date: date)
    return (lambda date: get_rolled_date(roll_type, date))

