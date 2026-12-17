import datetime as dtm

from .chrono.bconvention import BDayConvention, BDayConventionType
from .chrono.calendar import CalendarID
from .chrono.tenor import Tenor

# Return all business dates
def get_bdate_series(
    from_date: dtm.date, to_date: dtm.date, calendar: CalendarID | str = None,
    from_convention = BDayConventionType.Following, to_convention = BDayConventionType.Preceding,
) -> list[dtm.date]:
    from_date_adj = BDayConvention(from_convention, calendar).get_date(from_date)
    to_date_adj = BDayConvention(to_convention, calendar).get_date(to_date)
    return Tenor.bday(1, calendar=calendar).generate_series(from_date_adj, to_date_adj, inclusive=True)

# Returns last business date
def get_last_business_date(calendar: CalendarID | str = None, roll_time: dtm.time = None) -> dtm.date:
    val_dtm = dtm.datetime.now(roll_time.tzinfo if roll_time else None)
    val_dt = BDayConvention(BDayConventionType.Preceding, calendar).get_date(val_dtm.date())
    if val_dt < val_dtm.date():
        return val_dt
    if roll_time and val_dtm.time() < roll_time:
        return Tenor.bday(-1, calendar).get_date(val_dt)
    return val_dtm.date()

# Returns current business date rolling forward on holiday
def get_current_business_date(calendar: CalendarID | str = None, roll_time: dtm.time = None) -> dtm.date:
    val_dtm = dtm.datetime.now(roll_time.tzinfo if roll_time else None)
    val_dt = BDayConvention(BDayConventionType.Following, calendar).get_date(val_dtm.date())
    if val_dt > val_dtm.date():
        return val_dt
    if roll_time and val_dtm.time() >= roll_time:
        return Tenor.bday(1, calendar).get_date(val_dt)
    return val_dtm.date()
