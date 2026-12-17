from pydantic.dataclasses import dataclass
from dataclasses import field
import datetime as dtm

from ..base_class import NameClass
from ..currency import Currency
from ..chrono.calendar import CalendarID
from .data_series import DataSeries

# No validators for non-default classes like SortedDict, pandas.DataFrame
# https://docs.pydantic.dev/latest/usage/model_config/#arbitrary-types-allowed
@dataclass(config=dict(arbitrary_types_allowed = True))
class BaseInstrument(NameClass):
    currency: Currency = field(kw_only=True, default=Currency.USD)
    calendar: CalendarID = field(kw_only=True, default=CalendarID.USEX)
    data: DataSeries[dtm.date, float] = field(kw_only=True, default_factory=DataSeries)
    data_id: str | None = field(kw_only=True, default=None)
