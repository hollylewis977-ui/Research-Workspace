# River flow experiment history

This fictional study shows how to record a decision and use it to choose the next question. All dates and measurements are illustrative.

<!-- preserved handoff -->

## Original project state

Can a new forecast improve on using today’s river flow as tomorrow’s prediction? We agreed to adopt it only if it reduces mean absolute error in both a dry month and a wet month.

## Results at the March handoff

The reference forecast is ready. Both months have complete records. The [project brief](problem.md) defines the decision rule.

## Subsequent experiments

<!-- committed experiments -->

### 3 April · Dry month · First comparison

Mean absolute error fell from 4.0 to 3.0 m³/s. The candidate improved the dry-month forecast by 25%. We kept the reference in use while the wet-month comparison was pending.

**Evidence** · [Dry-month measurements](SOURCE_MAP.md#dry-month)

**Next action** · Check whether the same candidate also improves the wet-month forecast.

### 5 April · Wet month · Decision

Mean absolute error rose from 8.0 to 8.5 m³/s. The candidate missed the second requirement, so we retained the reference. The monthly averages alone cannot tell us which days account for the increase.

**Evidence** · [Wet-month measurements](SOURCE_MAP.md#wet-month) and [decision record](claim-map.md)

**Next action** · Check whether the extra error is concentrated on days when the river rose rapidly.
