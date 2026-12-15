<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/card-dark.svg">
  <img src="assets/card-light.svg" alt="I build the model and the system it lives in. A wind turbine turns at the speed of today's wind forecast for Fulda." width="100%">
</picture>

&nbsp;

I build backend software and the data systems behind it, mostly in C#, Python and SQL. I'm studying for an MSc in Data Science at Hochschule Fulda in Germany.

**[Portfolio](https://rohitsuryaa.com)** · **[LinkedIn](https://www.linkedin.com/in/rohitsuryaa/)** · **[Email](mailto:rohitsuryaas21@gmail.com)**

### Play against my bot

Click a column, then press the green button on the next page. My bot answers in about a minute.

<!-- game starts -->

<a href="https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=connect4%7C1&body=Just+press+the+green+button.+The+page+updates+in+about+a+minute."><img src="game/board/c1-a7534ecc.svg" width="7%" align="top" alt="Drop in column 1"></a><a href="https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=connect4%7C2&body=Just+press+the+green+button.+The+page+updates+in+about+a+minute."><img src="game/board/c2-a7534ecc.svg" width="7%" align="top" alt="Drop in column 2"></a><a href="https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=connect4%7C3&body=Just+press+the+green+button.+The+page+updates+in+about+a+minute."><img src="game/board/c3-a7534ecc.svg" width="7%" align="top" alt="Drop in column 3"></a><a href="https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=connect4%7C4&body=Just+press+the+green+button.+The+page+updates+in+about+a+minute."><img src="game/board/c4-66767058.svg" width="7%" align="top" alt="Drop in column 4"></a><a href="https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=connect4%7C5&body=Just+press+the+green+button.+The+page+updates+in+about+a+minute."><img src="game/board/c5-a7534ecc.svg" width="7%" align="top" alt="Drop in column 5"></a><a href="https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=connect4%7C6&body=Just+press+the+green+button.+The+page+updates+in+about+a+minute."><img src="game/board/c6-a7534ecc.svg" width="7%" align="top" alt="Drop in column 6"></a><a href="https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=connect4%7C7&body=Just+press+the+green+button.+The+page+updates+in+about+a+minute."><img src="game/board/c7-a7534ecc.svg" width="7%" align="top" alt="Drop in column 7"></a><img src="game/board/panel-91a2cdee.svg" width="50%" align="top" alt="Bot played column 4. Your move: click a column.">

Last players: [srohitsuryaa21](https://github.com/srohitsuryaa21)

<!-- game ends -->

### This page runs a model

My first paper was about wind turbines, so every morning this page forecasts the wind in Fulda and checks how yesterday's forecast did. More wind, faster turbine.

<!-- wind starts -->

**Today:** 3.7 m/s. **Yesterday:** forecast 4.5, measured 3.8 (replayed).

Over the past year it missed by 0.88 m/s on average. Guessing "same as yesterday" missed by 0.96, so the model is ahead. The first live forecast will be scored tomorrow.

<!-- wind ends -->

**Can you beat it?** Guess tomorrow's average wind in m/s: [1](https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=wind%7C1&body=Just+press+the+green+button.+You+can+change+the+number+in+the+title,+for+example+wind%7C3.4) · [2](https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=wind%7C2&body=Just+press+the+green+button.+You+can+change+the+number+in+the+title,+for+example+wind%7C3.4) · [3](https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=wind%7C3&body=Just+press+the+green+button.+You+can+change+the+number+in+the+title,+for+example+wind%7C3.4) · [4](https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=wind%7C4&body=Just+press+the+green+button.+You+can+change+the+number+in+the+title,+for+example+wind%7C3.4) · [5](https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=wind%7C5&body=Just+press+the+green+button.+You+can+change+the+number+in+the+title,+for+example+wind%7C3.4) · [6](https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=wind%7C6&body=Just+press+the+green+button.+You+can+change+the+number+in+the+title,+for+example+wind%7C3.4) · [8](https://github.com/srohitsuryaa21/srohitsuryaa21/issues/new?title=wind%7C8&body=Just+press+the+green+button.+You+can+change+the+number+in+the+title,+for+example+wind%7C3.4)

You can check a weather app. The model can't.

<!-- guess starts -->

No guesses have been scored yet.

<!-- guess ends -->

<details>
<summary>How it works</summary>
<br>

```mermaid
flowchart LR
    A[Weather data] --> B[Retrain the model] --> C[Forecast today] --> D[Score the past year] --> E[Redraw this page]
```

A GitHub Action runs it once a day. The model is a ridge regression in [plain NumPy](wind/model.py), trained on six years of daily weather from [Open-Meteo](https://open-meteo.com/). Once a forecast is in [the log](wind/log.json), it is never changed. Days before the page went live are replayed, using only the data from before each day.

The bot for Connect Four looks six moves ahead with [minimax and alpha-beta pruning](game/connect4.py). A click opens a GitHub issue, and an Action plays the move, redraws the board and closes the issue.

</details>

### How I work

**Try the simple model first.** In [Supply Chain Intelligence](https://github.com/srohitsuryaa21/supply-chain-forecasting), SARIMA had an 18.5% error. XGBoost had 26.9%.

**Put the rules in code, not in the prompt.** [GuardCart](https://github.com/srohitsuryaa21/guardcart) is a shopping agent that can't break its budget, and PayPal approval comes before any payment.

**Say what you couldn't measure.** Formula 1 doesn't publish battery data, so [SOC Silverstone](https://github.com/srohitsuryaa21/SOC-Silverstone-2026) estimates it and says so.

**Fail into a safe state.** In [Embedded Vehicle Control](https://github.com/srohitsuryaa21/embedded-vehicle-control), an emergency stop stays on until someone resets it properly.

### Case studies

<a href="https://rohitsuryaa.com/work/jumo-laser-trimming/"><img src="assets/jumo-laser-trimming.jpg" alt="JUMO Laser Trimming case study" width="49%"></a>
<a href="https://rohitsuryaa.com/work/luxury-concierge/"><img src="assets/luxury-concierge.jpg" alt="Luxury Concierge Agent case study" width="49%"></a>
<a href="https://rohitsuryaa.com/work/supply-chain-intelligence/"><img src="assets/supply-chain-intelligence.jpg" alt="Supply Chain Intelligence case study" width="49%"></a>
<a href="https://rohitsuryaa.com/work/windmill-pitch-prediction/"><img src="assets/windmill-pitch-prediction.jpg" alt="Windmill Pitch Prediction case study" width="49%"></a>
