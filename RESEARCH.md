# Research note: forecasting the canteen's demand

## 1. What I noticed in the data

I used 3883 clean orders from 2026-07-08 to 2026-09-15 (10 weeks).

- **Weekdays matter a lot.** Wednesday is the busiest day (122.9 items sold on average) and Sunday the slowest
  (28.8). Saturday (54.2) is also much quieter than Monday to Friday (about 98 to 123).
- **Demand is growing.** Weekly sales rose from 526 items in the first week to 797 in the last, about 50% more.

So a good method has to handle both the weekday pattern and the upward trend.

## 2. The methods I compared

I hid my last 7 days (2026-09-09 to 2026-09-15), forecast them from the weeks before, and measured the error with
`mae()`. One week can be lucky, so I also averaged the error over the last 6 weeks, each forecast only from earlier
data. MAE is the average number of portions the forecast is wrong by, per item per day. Lower is better.

| Method | How it works, in one line | MAE, last week | MAE, average of 6 weeks |
| --- | --- | --- | --- |
| Simple guess | Next Monday = last Monday | 4.29 | 3.89 |
| Same-weekday average | Next Monday = average of the last 4 Mondays | 3.19 | 3.06 |
| Regression per item | Trend + weekday level, fitted for each item | 3.23 | 3.10 |
| **Regression on total x item share** | Trend + weekday level on all sales, split by item share | **3.10** | **2.78** |

## 3. What I chose and why

I chose **regression on total sales, split by item share**.

- It had the lowest error, both on the hidden week and on average over 6 weeks.
- It uses both patterns I saw: the weekday level and the growth.
- One item sells only a few portions a day, so its own numbers jump around. The canteen's total is much steadier,
  which makes the trend easier to estimate.
- It is easy to explain to the manager: first estimate how busy the day will be, then divide it between the items by
  how popular each one is.

Its limit: every item gets the same weekday pattern and growth. An item that is becoming more popular, or sells
mainly on one day, would not be picked up.

## 4. One number that shows it works

On the hidden week the error is 3.10 against 4.29 for the simple guess, **about 28% lower** (2.78 against 3.89 on average over 6 weeks).

## 5. What I would try next

Holiday and exam-week calendars, weather, item shares that change by weekday or over recent weeks, and cooking a
small safety margin on items where running out is worse than wasting.
