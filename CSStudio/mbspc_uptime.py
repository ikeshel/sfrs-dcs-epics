"""Format the MBS uptime readback for Phoebus Display Builder.

Author: Irakli Keshelashvili <i.keshelashvili@gsi.de>
"""

import math
from java.math import BigDecimal
from org.epics.vtype import Alarm, AlarmSeverity, Time, VNumber, VString


pv = pvs[0]
sample = pv.read()
alarm = Alarm.alarmOf(sample)
text = "Unavailable"
tooltip = "Uptime unavailable"

if isinstance(sample, VNumber) and alarm.getSeverity().ordinal() < AlarmSeverity.INVALID.ordinal():
    seconds = float(sample.getValue())
    if seconds >= 0 and not math.isinf(seconds):
        days, minutes = divmod(int(seconds) // 60, 24 * 60)
        hours, minutes = divmod(minutes, 60)
        text = "%dd %02dh %02dm" % (days, hours, minutes)
        tooltip = BigDecimal.valueOf(seconds).stripTrailingZeros().toPlainString() + " seconds"

# The script PV tracks disconnection independently of this formatted value.
if alarm == Alarm.disconnected():
    alarm = Alarm.none()
widget.runtimePropValue().setValue(VString.of(text, alarm, Time.timeOf(sample)))
widget.propTooltip().setValue(tooltip + "\n" + pv.getName())
