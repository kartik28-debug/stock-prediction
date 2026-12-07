# Stock Prediction & Investor Risk Assessment

An ongoing exploration of Machine Learning, quantitative finance, financial data analysis, and investor risk profiling.

This repository contains two independent components:

1. **Stock Prediction System** – An experimental attempt to predict stock market direction using historical market data and technical indicators.
2. **Investor Risk Assessment Engine** – A rule-based system designed to estimate an individual's financial risk capacity and risk tolerance.

Both components are currently under development. This repository also documents the challenges, limitations, and future directions identified during development.

---

# Part 1: Stock Prediction System

## 1. Objective

The objective was to explore whether historical stock market data, technical indicators, and broader market conditions could be used to predict future stock price movements.

Rather than relying exclusively on a company's historical prices, the approach also considered external market indicators to capture broader market behaviour.

## 2. Data Collection

Historical financial data was collected using the `yfinance` library.

**Data sources:**
- Reliance Industries (RELIANCE.NS)
- NIFTY 50 (^NSEI)
- India VIX (^INDIAVIX)

**Dataset details:**
- Time period: January 2021 – August 2026
- Approximately 1,394 daily observations for Reliance
- Daily OHLCV data (Open, High, Low, Close, Volume)

NIFTY 50 was included to capture overall market movements, while India VIX was considered as an indicator of market volatility and uncertainty.

## 3. Planned Feature Engineering

The intended feature set included:

**Price and Return Features**
- Daily, 5-day and 20-day returns
- Rolling volatility
- Moving averages
- Price-to-moving-average ratios

**Technical Indicators**
- Relative Strength Index (RSI)
- Moving Average Convergence Divergence (MACD)
- Volume-based indicators

**Market Indicators**
- NIFTY returns
- India VIX levels
- Relative stock performance against the broader market

The objective was to combine stock-specific information with broader market conditions.

## 4. Challenges and Limitations

During development, several problems became apparent.

### A. Limited Historical Data

The initial dataset contained approximately 1,394 daily observations for a single stock.

This created limitations:
- Limited training samples for complex models.
- Difficulty capturing different market regimes.
- Risk of overfitting when introducing a large number of features.
- Limited ability to establish whether patterns generalize across different stocks and market conditions.

A larger, more diverse dataset covering multiple stocks and market conditions would be necessary for a stronger experiment.

### B. Noise and Market Unpredictability

Stock market data contains substantial noise.

Daily price movements are influenced by multiple interacting factors, including:
- Macroeconomic developments.
- Company announcements.
- Institutional buying and selling.
- Global market movements.
- Unexpected geopolitical and economic events.

Technical indicators derived from historical prices cannot fully capture these influences.

Consequently, identifying meaningful predictive signals from historical price data alone is difficult.

### C. News Sentiment Analysis

News sentiment was identified as a potentially useful additional feature.

However, capturing reliable and time-aligned financial news data became a major limitation.

The challenges included:
- Dependence on external news sources and APIs.
- Limited access to historical news datasets.
- Difficulty mapping news articles to individual companies.
- Converting unstructured news into meaningful numerical sentiment scores.
- Aligning publication timestamps with actual market trading sessions.

Relying on incomplete external sentiment data could introduce inconsistencies and unreliable features.

This remains an area for further exploration.

### D. Model Selection and Evaluation

The initial stage focused on data collection and preparation. A complete predictive model and rigorous evaluation pipeline have not yet been implemented.

Therefore, no verified prediction accuracy or trading performance is claimed.

## 5. Planned Future Work

The next stage was intended to explore different machine learning approaches.

**XGBoost**
- Handle nonlinear relationships between engineered features.
- Identify interactions between technical and market indicators.
- Establish a stronger tabular ML baseline.

**LSTM (Long Short-Term Memory)**
- Explore sequential patterns in historical stock data.
- Capture temporal dependencies across multiple trading sessions.
- Compare sequence-based learning against traditional ML approaches.

Additional planned improvements:
- Expand the dataset across multiple NSE-listed companies.
- Improve missing-data handling.
- Explore reliable financial news and sentiment data sources.
- Implement chronological train/validation/test splits.
- Use walk-forward validation.
- Compare models using appropriate classification metrics.
- Explore realistic backtesting with transaction costs.

The objective is to determine whether these approaches provide meaningful improvements over simple baseline models, rather than assuming that more complex models will perform better.

---

# Part 2: Investor Risk Assessment Engine

## 1. Objective

The second component explores a different problem: assessing an individual's financial capacity and psychological willingness to take investment risks.

The idea was to develop an explainable risk-scoring mechanism that converts user information and questionnaire responses into a structured risk profile.

Unlike the stock prediction component, this system does not use machine learning. It currently uses a deterministic, rule-based scoring approach.

## 2. Architecture

The system is divided into three major stages.

### A. User Profile

A structured user profile is defined using Python dataclasses.

The input parameters include:

**Financial Information**
- Monthly salary
- Savings
- Existing debt
- Monthly expenses
- Emergency fund
- Number of dependents

**Personal Information**
- Age
- Expected retirement age
- Investment horizon

**Behavioural Information**
- Market experience
- Reaction to market losses

### B. Feature Engineering

Raw user inputs are converted into normalized scores between 0 and 100.

Implemented scoring functions include:

- Age score
- Income score
- Debt-to-income score
- Dependents score
- Emergency fund score
- Investment horizon score
- Years-to-retirement score
- Market experience score
- Loss reaction score

This separates raw questionnaire inputs from the final scoring mechanism.

### C. Risk Score Calculation

The system calculates two independent scores.

**1. Risk Capacity**

Estimates the financial ability of an individual to withstand investment losses.

It considers income, debt, emergency savings, dependents, age, and investment horizon.

**2. Risk Tolerance**

Estimates an individual's willingness to accept investment risk.

It currently uses market experience and behavioural responses to hypothetical losses.

The two scores are combined using either:

- Average method: Equal weighting of capacity and tolerance.
- Minimum method: Uses the more conservative of the two scores.

A safety gate also limits the final score when the emergency fund covers less than one month of expenses.

The final score is classified into three categories:

| Score | Classification |
|---|---|
| Below 34 | Conservative |
| 34–66 | Moderate |
| 67–100 | Aggressive |

The system also calculates the estimated investable surplus after accounting for the emergency fund.

## 3. Current Implementation

The file `v1-risk-score.py` contains:

- User profile dataclass.
- Individual feature-scoring functions.
- Normalization and clamping utilities.
- Weighted risk capacity calculation.
- Weighted risk tolerance calculation.
- Final risk score computation.
- Risk classification.
- Example user profiles for testing.

The implementation focuses on modularity and explainability. Each component of the final score can be inspected independently.

## 4. Limitations

The current implementation is a prototype and has several limitations.

**A. Manually Defined Weights**

The weights assigned to individual features are currently predefined. They have not been calibrated against historical investor behaviour or validated financial suitability datasets.

**B. Simplified Risk Classification**

The Conservative, Moderate, and Aggressive categories use fixed score thresholds. These thresholds are not empirically validated.

**C. Limited Behavioural Assessment**

Risk tolerance is currently estimated using only market experience and responses to hypothetical losses.

Actual investor behaviour can be considerably more complex.

**D. Input Validation**

The current implementation needs stronger validation for invalid inputs, such as negative expenses, inconsistent retirement ages, or zero income.

**E. No User Interface or Data Collection**

The current version only implements the backend scoring logic.

A questionnaire, persistent data storage, and a user-facing interface have not yet been developed.

## 5. Planned Improvements

Potential future improvements include:

- Developing a structured investor questionnaire.
- Adding stronger input validation.
- Refining risk capacity and tolerance calculations.
- Evaluating alternative weighting mechanisms.
- Introducing more detailed behavioural indicators.
- Building a frontend for collecting user information.
- Storing and exporting user risk assessment results.
- Testing the scoring system against suitable reference datasets.

The long-term objective is to develop an explainable investor profiling system with a clear separation between financial capacity and psychological risk tolerance.

---

# Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core development |
| Pandas & NumPy | Data processing |
| yfinance | Historical financial data |
| Matplotlib & Seaborn | Data visualization |
| Scikit-learn | Planned ML experimentation |
| XGBoost | Planned predictive modelling |
| TensorFlow/Keras | Planned LSTM experimentation |

# Project Status

| Component | Status |
|---|---|
| Historical market data collection | Initial implementation |
| Market data integration | Implemented |
| Complete feature engineering | Pending |
| XGBoost model | Planned |
| LSTM model | Planned |
| News sentiment integration | Unresolved |
| Risk capacity scoring | Implemented |
| Risk tolerance scoring | Implemented |
| Risk score classification | Implemented |
| Questionnaire and frontend | Pending |

---

## Disclaimer

This repository is an educational and experimental project focused on machine learning and financial data analysis.

The prediction component has not been validated for live trading, and the risk assessment engine is not a professionally validated investor suitability tool. Neither should be treated as a source of investment recommendations.
