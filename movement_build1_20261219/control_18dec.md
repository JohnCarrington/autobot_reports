# 18 Dec control case: five scales at the STP walkthrough moments (actual ticks)

Phase = latest defining evidence on that frame relative to its own last established leg (htf_context.py). No permission is implied.


## STP SELL at 06:12:00 UTC (state from everything known before this moment)

| frame | structure | last established leg | phase | origin | protected | observed extreme | retrace pips | quality |
|---|---|---|---|---|---|---|---|---|
| 1w | mixed | down | correction | 13675.5 | 13567.9 | 12711.6 | 95.4 | quote |
| 1d | down | down | correction | 13503.1 | 13062.8 | 12711.6 | 95.4 | quote |
| 4h | down | down | correction | 13062.8 | 12863.3 | 12711.6 | 95.4 | quote |
| 1h | up | up | correction | 12711.6 | 12759.8 | 12807.5 | 0.5 | quote |
| 5m | mixed | down | failed_extension_swing | 12802.6 | 12795.4 | 12788 | 19.0 | quote |
- premise BUY on 1h: **support** (phase correction; extension 06:09:46 12807.5)
- premise SELL on 1h: **contradict** (phase correction; extension 06:09:46 12807.5)
- premise BUY on 5m: **support** (phase failed_extension_swing; higher_low 05:45:00 12791.9)
- premise SELL on 5m: **contradict** (phase failed_extension_swing; higher_low 05:45:00 12791.9)

## STP BUY at 09:01:00 UTC (state from everything known before this moment)

| frame | structure | last established leg | phase | origin | protected | observed extreme | retrace pips | quality |
|---|---|---|---|---|---|---|---|---|
| 1w | mixed | down | correction | 13675.5 | 13567.9 | 12711.6 | 69.7 | quote |
| 1d | down | down | correction | 13503.1 | 13062.8 | 12711.6 | 69.7 | quote |
| 4h | down | down | correction | 13062.8 | 12863.3 | 12711.6 | 69.7 | quote |
| 1h | range | up | correction | 12711.6 | 12759.8 | 12817.7 | 36.4 | quote |
| 5m | mixed | down | failed_extension_swing | 12802.6 | 12791 | 12778.7 | 2.6 | quote |
- premise BUY on 1h: **support** (phase correction; extension 06:48:47 12817.7)
- premise SELL on 1h: **contradict** (phase correction; extension 06:48:47 12817.7)
- premise BUY on 5m: **support** (phase failed_extension_swing; higher_low 08:40:00 12781.2)
- premise SELL on 5m: **contradict** (phase failed_extension_swing; higher_low 08:40:00 12781.2)

## STP SELL (failed passage) at 14:00:14 UTC (state from everything known before this moment)

| frame | structure | last established leg | phase | origin | protected | observed extreme | retrace pips | quality |
|---|---|---|---|---|---|---|---|---|
| 1w | mixed | down | correction | 13675.5 | 13567.9 | 12711.6 | 88.6 | quote |
| 1d | down | down | correction | 13503.1 | 13062.8 | 12711.6 | 88.6 | quote |
| 4h | down | down | correction | 13062.8 | 12863.3 | 12711.6 | 88.6 | quote |
| 1h | up | up | correction | 12711.6 | 12773.5 | 12817.7 | 17.5 | quote |
| 5m | up | up | correction | 12789.3 | 12790.6 | 12804.7 | 4.5 | quote |
- premise BUY on 1h: **support** (phase correction; extension 06:48:47 12817.7)
- premise SELL on 1h: **contradict** (phase correction; extension 06:48:47 12817.7)
- premise BUY on 5m: **support** (phase correction; extension 13:57:17 12804.7)
- premise SELL on 5m: **contradict** (phase correction; extension 13:57:17 12804.7)

## STP BUY (terminal) at 15:00:14 UTC (state from everything known before this moment)

| frame | structure | last established leg | phase | origin | protected | observed extreme | retrace pips | quality |
|---|---|---|---|---|---|---|---|---|
| 1w | mixed | down | correction | 13675.5 | 13567.9 | 12711.6 | 58.9 | quote |
| 1d | down | down | correction | 13503.1 | 13062.8 | 12711.6 | 58.9 | quote |
| 4h | down | down | correction | 13062.8 | 12863.3 | 12711.6 | 58.9 | quote |
| 1h | up | up | invalidated | 12711.6 | 12773.5 | 12817.7 | None | quote |
| 5m | mixed | up | breach_held | 12789.3 | 12790.6 | 12804.7 | 34.2 | quote |
- premise BUY on 1h: **unresolved** (phase invalidated; structural_invalidation 14:45:00 )
- premise SELL on 1h: **unresolved** (phase invalidated; structural_invalidation 14:45:00 )
- premise BUY on 5m: **contradict** (phase breach_held; breach_held_at_m5_close 14:25:00 12790.2)
- premise SELL on 5m: **support** (phase breach_held; breach_held_at_m5_close 14:25:00 12790.2)

## Evidence 06:00–16:00 (no raw tick crossings, no per-tick extensions)

| time UTC | frame | event | price | reference (price, known, source) | via | detail |
|---|---|---|---|---|---|---|
| 07:40:00 | 5m | failed_breach_closed_inside | 12788.7 | 12795.4 12-18T05:30 historic swing high | episode | opened 2026-12-18T05:35:56.491000+00:00, raw crossings 2 |
| 08:00:00 | 1h | higher_high | 12803.2 | 12800.6 12-18T00:00 1h swing high | 1h provider | confirmed swing comparison |
| 08:00:00 | 1h | structure_range |  |    | 1h provider | analyser.context_hourly HourlyView/HourlyClassifier |
| 08:28:58 | 5m | breach_episode_open | 12791.7 | 12791 12-18T08:15 historic swing high | episode | quote |
| 08:30:00 | 5m | failed_breach_closed_inside | 12789.8 | 12791 12-18T08:15 historic swing high | episode | opened 2026-12-18T08:28:58.334000+00:00, raw crossings 1 |
| 08:30:10 | 5m | breach_episode_open | 12791.1 | 12791 12-18T08:15 historic swing high | episode | quote |
| 08:35:00 | 5m | failed_breach_closed_inside | 12785.7 | 12791 12-18T08:15 historic swing high | episode | opened 2026-12-18T08:30:10.047000+00:00, raw crossings 1 |
| 09:28:50 | 5m | breach_episode_open | 12787.8 | 12787.4 12-18T09:25 historic swing high | episode | quote |
| 09:30:00 | 5m | failed_breach_closed_inside | 12787.3 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T09:28:50.179000+00:00, raw crossings 2 |
| 09:30:00 | 5m | breach_episode_open | 12787.5 | 12787.4 12-18T09:25 historic swing high | episode | quote |
| 09:35:00 | 5m | failed_breach_closed_inside | 12785.4 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T09:30:00.653000+00:00, raw crossings 13 |
| 09:37:37 | 5m | breach_episode_open | 12787.8 | 12787.4 12-18T09:25 historic swing high | episode | quote |
| 09:40:00 | 5m | failed_breach_closed_inside | 12787.3 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T09:37:37.271000+00:00, raw crossings 5 |
| 09:40:31 | 5m | breach_episode_open | 12787.5 | 12787.4 12-18T09:25 historic swing high | episode | quote |
| 09:45:00 | 5m | failed_breach_closed_inside | 12785.8 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T09:40:31.568000+00:00, raw crossings 4 |
| 09:45:25 | 5m | breach_episode_open | 12787.5 | 12787.4 12-18T09:25 historic swing high | episode | quote |
| 09:50:00 | 5m | failed_breach_closed_inside | 12784.7 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T09:45:25.461000+00:00, raw crossings 6 |
| 09:51:25 | 5m | breach_episode_open | 12787.5 | 12787.4 12-18T09:25 historic swing high | episode | quote |
| 09:55:00 | 5m | breach_held_at_m5_close | 12791.5 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T09:51:25.628000+00:00, raw crossings 11 |
| 10:00:00 | 1h | higher_high | 12817.7 | 12803.2 12-18T08:00 1h swing high | 1h provider | confirmed swing comparison |
| 10:10:00 | 5m | failed_breach_closed_inside | 12784.5 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T09:51:25.628000+00:00, raw crossings 22 |
| 10:36:04 | 5m | breach_episode_open | 12787.9 | 12787.4 12-18T09:25 historic swing high | episode | quote |
| 10:40:00 | 5m | breach_held_at_m5_close | 12788.5 | 12787.4 12-18T09:25 historic swing high | episode | opened 2026-12-18T10:36:04.685000+00:00, raw crossings 4 |
| 10:40:00 | 5m | structure_established |  | 12773.5 12-18T09:20 historic swing low | 5m close | historic NMS HH/HL |
| 10:40:00 | 5m | episode_superseded | 12787.9 | 12787.4 12-18T09:25 historic swing high | episode | structure_established |
| 12:56:18 | 5m | breach_episode_open | 12790.2 | 12790.4 12-18T12:35 historic swing low | episode | quote |
| 13:00:00 | 5m | failed_breach_closed_inside | 12792.2 | 12790.4 12-18T12:35 historic swing low | episode | opened 2026-12-18T12:56:18.296000+00:00, raw crossings 3 |
| 13:00:00 | 1h | higher_low | 12773.5 | 12759.8 12-18T02:00 1h swing low | 1h provider | confirmed swing comparison |
| 13:00:00 | 1h | protection_updated |  | 12773.5 12-18T13:00 1h protecting swing | 1h provider | analyser.context_hourly HourlyView/HourlyClassifier |
| 13:15:00 | 5m | structure_established |  | 12801.9 12-18T12:05 historic swing high | 5m close | historic NMS LH/LL |
| 13:15:00 | 5m | breach_episode_open | 12802.9 | 12800 12-18T12:55 historic swing high | episode | quote |
| 13:20:00 | 5m | breach_held_at_m5_close | 12804.5 | 12800 12-18T12:55 historic swing high | episode | opened 2026-12-18T13:15:00.023000+00:00, raw crossings 1 |
| 13:35:00 | 5m | failed_breach_closed_inside | 12793.7 | 12800 12-18T12:55 historic swing high | episode | opened 2026-12-18T13:15:00.023000+00:00, raw crossings 2 |
| 13:37:21 | 5m | breach_episode_open | 12800.2 | 12800 12-18T12:55 historic swing high | episode | quote |
| 13:40:00 | 5m | failed_breach_closed_inside | 12799.6 | 12800 12-18T12:55 historic swing high | episode | opened 2026-12-18T13:37:21.139000+00:00, raw crossings 21 |
| 13:40:07 | 5m | breach_episode_open | 12800.7 | 12800 12-18T12:55 historic swing high | episode | quote |
| 13:45:00 | 5m | breach_held_at_m5_close | 12806.2 | 12800 12-18T12:55 historic swing high | episode | opened 2026-12-18T13:40:07.823000+00:00, raw crossings 2 |
| 13:50:00 | 5m | failed_breach_closed_inside | 12799.7 | 12800 12-18T12:55 historic swing high | episode | opened 2026-12-18T13:40:07.823000+00:00, raw crossings 6 |
| 13:50:06 | 5m | breach_episode_open | 12800.1 | 12800 12-18T12:55 historic swing high | episode | quote |
| 13:55:00 | 5m | breach_held_at_m5_close | 12800.7 | 12800 12-18T12:55 historic swing high | episode | opened 2026-12-18T13:50:06.355000+00:00, raw crossings 8 |
| 13:55:00 | 5m | structure_established |  | 12789.3 12-18T13:15 historic swing low | 5m close | historic NMS HH/HL |
| 13:55:00 | 5m | episode_superseded | 12800.1 | 12800 12-18T12:55 historic swing high | episode | structure_established |
| 14:09:44 | 5m | breach_episode_open | 12790.3 | 12790.6 12-18T13:55 historic swing low | episode | quote |
| 14:10:00 | 5m | breach_held_at_m5_close | 12790.1 | 12790.6 12-18T13:55 historic swing low | episode | opened 2026-12-18T14:09:44.183000+00:00, raw crossings 4 |
| 14:20:00 | 5m | failed_breach_closed_inside | 12790.9 | 12790.6 12-18T13:55 historic swing low | episode | opened 2026-12-18T14:09:44.183000+00:00, raw crossings 6 |
| 14:20:16 | 5m | breach_episode_open | 12790.4 | 12790.6 12-18T13:55 historic swing low | episode | quote |
| 14:25:00 | 5m | breach_held_at_m5_close | 12790.2 | 12790.6 12-18T13:55 historic swing low | episode | opened 2026-12-18T14:20:16.883000+00:00, raw crossings 15 |
| 14:39:05 | 1h | breach_episode_open | 12773.4 | 12773.5 12-18T13:00 1h protecting swing | episode | quote |
| 14:40:00 | 1h | breach_held_at_m5_close | 12771.3 | 12773.5 12-18T13:00 1h protecting swing | episode | opened 2026-12-18T14:39:05.981000+00:00, raw crossings 3 |
| 14:45:00 | 1h | structural_invalidation |  | 12773.5 12-18T13:00 1h protecting swing | 1h provider | analyser.context_hourly HourlyView/HourlyClassifier |
| 14:45:00 | 1h | episode_superseded | 12773.4 | 12773.5 12-18T13:00 1h protecting swing | episode | structural_invalidation |
| 15:40:00 | 5m | structure_established |  | 12809.2 12-18T14:05 historic swing high | 5m close | historic NMS LH/LL |
| 15:40:00 | 5m | episode_superseded | 12790.4 | 12790.6 12-18T13:55 historic swing low | episode | structure_established |
| 15:52:02 | 5m | breach_episode_open | 12780.8 | 12780.6 12-18T15:40 historic swing high | episode | quote |
| 15:55:00 | 5m | failed_breach_closed_inside | 12775.9 | 12780.6 12-18T15:40 historic swing high | episode | opened 2026-12-18T15:52:02.855000+00:00, raw crossings 1 |
