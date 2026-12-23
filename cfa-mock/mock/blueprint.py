"""Exam structure. Counts sit inside the published 2027 topic weight ranges."""

SESSION_MINUTES = 135

# id: (name, session, questions in full mock, weight range %, subtopics used by the generator)
TOPICS = {
    "ethics": ("Ethical and Professional Standards", 1, 22, (10, 15), [
        "professionalism and independence", "material nonpublic information and market manipulation",
        "duties to clients and suitability", "duties to employers", "conflicts of interest and referral fees",
        "performance presentation and GIPS"]),
    "quant": ("Quantitative Methods", 1, 21, (11, 14), [
        "time value of money", "return measures", "probability and Bayes formula",
        "sampling and confidence intervals", "hypothesis testing", "simple linear regression"]),
    "econ": ("Economics", 1, 13, (6, 9), [
        "market structures", "business cycles", "fiscal policy", "monetary policy",
        "international trade", "exchange rates"]),
    "fsa": ("Financial Statement Analysis", 1, 21, (11, 14), [
        "income statement", "balance sheet", "cash flow statement", "inventories",
        "long-lived assets", "income taxes", "financial ratios"]),
    "corp": ("Corporate Finance", 1, 13, (6, 9), [
        "business structures and governance", "working capital and liquidity",
        "capital investment decisions", "cost of capital", "capital structure and leverage"]),
    "equity": ("Equities", 2, 22, (11, 14), [
        "market organization and order types", "security market indexes", "market efficiency",
        "company and industry analysis", "dividend discount and multiplier valuation"]),
    "fixed_income": ("Fixed Income", 2, 22, (11, 14), [
        "bond features", "bond pricing and yields", "term structure and spot rates",
        "duration and convexity", "credit risk", "securitization"]),
    "derivatives": ("Derivatives and Risk Management", 2, 13, (6, 9), [
        "forwards and futures", "swaps", "option payoffs", "put-call parity", "arbitrage and replication"]),
    "alts": ("Alternative Investments", 2, 13, (6, 9), [
        "private capital", "real estate and infrastructure", "natural resources",
        "hedge funds and fees", "digital assets"]),
    "portfolio": ("Portfolio Construction", 2, 20, (8, 12), [
        "portfolio risk and return", "capital asset pricing model", "investment policy statement",
        "behavioural biases", "risk management"]),
}
