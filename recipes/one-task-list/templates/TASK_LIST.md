# Example Ltd, the task list of a flower shop

Example Ltd and everything here are invented. Workers: Ana and Tom (people), Agent Office and Agent Orders.

## The list on 2027-05-03 at 17:00

| Task | Done when | Who | Report by | State | Proof or reason |
|---|---|---|---|---|---|
| T1 | The invoice of the flower wholesaler, 180 pounds, is paid once |  |  | done | bank reference PAY-0412 |
| T2 | The van is booked for Friday's wedding |  |  | free | The hire firm has no van on Friday |
| T3 | The quote for the hotel is sent | Agent Office | 2027-05-04 10:00 | taken |  |
| T4 | 200 roses for the wedding are ordered once |  |  | done | order confirmation ORD-0098 |

## How it got there

Events: take, report, check (looked in the outside record; the note begins with happened, did not happen or not known), start (says what is about to be sent, paid or booked), effect (sent, paid or booked), done, back.

| Time | Task | Who | Event | Note |
|---|---|---|---|---|
| 2027-05-03 09:00 | T1 | Agent Orders | take | report by 2027-05-03 10:00 |
| 2027-05-03 09:05 | T2 | Tom | take | report by 2027-05-03 12:00 |
| 2027-05-03 09:19 | T1 | Agent Orders | start | payment of 180 pounds |
| 2027-05-03 09:20 | T1 | Agent Orders | effect | paid 180 pounds, PAY-0412; then silent |
| 2027-05-03 10:30 | T1 | Agent Office | take | report by 2027-05-03 11:30 |
| 2027-05-03 10:35 | T1 | Agent Office | check | happened: bank PAY-0412, 180 pounds, paid at 09:20 |
| 2027-05-03 10:40 | T1 | Agent Office | done | bank reference PAY-0412 |
| 2027-05-03 11:00 | T2 | Tom | back | The hire firm has no van on Friday |
| 2027-05-03 13:00 | T4 | Agent Orders | take | report by 2027-05-03 14:00 |
| 2027-05-03 13:50 | T4 | Agent Orders | start | order of 200 roses by e-mail; then silent |
| 2027-05-03 14:05 | T4 | Ana | take | report by 2027-05-03 15:00 |
| 2027-05-03 14:10 | T4 | Ana | check | not known: nothing in the sent messages, it may still be under way |
| 2027-05-03 14:15 | T4 | Ana | check | did not happen: it was still in the outbox, which confirms it is stopped |
| 2027-05-03 14:20 | T4 | Ana | start | order of 200 roses by e-mail |
| 2027-05-03 14:21 | T4 | Ana | effect | order sent |
| 2027-05-03 14:40 | T4 | Ana | done | order confirmation ORD-0098 |
| 2027-05-03 16:00 | T3 | Agent Office | take | report by 2027-05-04 10:00 |
