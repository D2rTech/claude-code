"""Calculation questions. Each generator takes a seeded Random and returns
(stem, correct, wrong1, wrong2, explanation). Answers are computed, never typed."""

GENERATORS = {}


def gen(topic):
    def register(fn):
        def distinct(r):
            while True:  # redraw if rounding makes two options identical
                row = fn(r)
                if len(set(row[1:4])) == 3:
                    return row
        GENERATORS.setdefault(topic, {})[fn.__name__] = distinct
        return distinct
    return register


def pct(x):
    return f"{x * 100:.2f}%"


def money(x):
    return f"${x:,.2f}"


# ---------------------------------------------------------------- quant
@gen("quant")
def future_value(r):
    pv, rate, n, m = r.randrange(5, 51) * 1000, r.randrange(4, 13) / 100, r.randrange(3, 11), r.choice([4, 12])
    fv = pv * (1 + rate / m) ** (m * n)
    freq = {4: "quarterly", 12: "monthly"}[m]
    return (f"An investor deposits {money(pv)} at a stated annual rate of {pct(rate)} compounded {freq}. "
            f"The value after {n} years is closest to:",
            money(fv), money(pv * (1 + rate) ** n), money(pv * (1 + rate * n)),
            f"FV = {money(pv)} x (1 + {rate:.4f}/{m})^({m} x {n}) = {money(fv)}.")


@gen("quant")
def effective_annual_rate(r):
    rate, m = r.randrange(6, 25) / 100, r.choice([4, 12, 365])
    ear = (1 + rate / m) ** m - 1
    return (f"A loan quotes a stated annual rate of {pct(rate)} with {m} compounding periods per year. "
            "Its effective annual rate is closest to:",
            pct(ear), pct(rate), pct((1 + rate / 2) ** 2 - 1),
            f"EAR = (1 + {rate:.4f}/{m})^{m} - 1 = {pct(ear)}.")


@gen("quant")
def geometric_mean(r):
    a, b, c = r.randrange(12, 31) / 100, -r.randrange(8, 25) / 100, r.randrange(3, 16) / 100
    g = ((1 + a) * (1 + b) * (1 + c)) ** (1 / 3) - 1
    am = (a + b + c) / 3
    return (f"A fund returned {pct(a)}, {pct(b)} and {pct(c)} in three successive years. "
            "Its geometric mean annual return is closest to:",
            pct(g), pct(am), pct((1 + a) * (1 + b) * (1 + c) - 1),
            f"[(1{a:+.2f})(1{b:+.2f})(1{c:+.2f})]^(1/3) - 1 = {pct(g)}.")


@gen("quant")
def bayes(r):
    p, hit, false = r.randrange(10, 41) / 100, r.randrange(70, 91) / 100, r.randrange(10, 36) / 100
    total = hit * p + false * (1 - p)
    post = hit * p / total
    return (f"A company beats earnings with prior probability {pct(p)}. A screen flags {pct(hit)} of companies "
            f"that go on to beat and {pct(false)} of those that do not. Given a flag, the probability of a beat is closest to:",
            pct(post), pct(hit * p), pct(total),
            f"P(beat|flag) = {hit:.2f} x {p:.2f} / {total:.4f} = {pct(post)}.")


@gen("quant")
def standard_error(r):
    s, n = r.randrange(8, 31), r.choice([36, 49, 64, 81, 100, 144])
    mean = r.randrange(4, 15)
    se = s / n ** 0.5
    lo, hi = mean - 1.96 * se, mean + 1.96 * se
    return (f"A sample of {n} monthly observations has a mean of {mean:.2f} and a standard deviation of {s:.2f}. "
            "Using z = 1.96, the 95% confidence interval for the population mean is closest to:",
            f"{lo:.2f} to {hi:.2f}",
            f"{mean - 1.96 * s:.2f} to {mean + 1.96 * s:.2f}",
            f"{mean - se:.2f} to {mean + se:.2f}",
            f"Standard error = {s}/sqrt({n}) = {se:.3f}; interval = {mean} +/- 1.96 x {se:.3f}.")


@gen("quant")
def money_weighted_vs_twr(r):
    r1, r2 = r.randrange(5, 26) / 100, -r.randrange(5, 21) / 100
    twr = ((1 + r1) * (1 + r2)) ** 0.5 - 1
    return (f"A portfolio returns {pct(r1)} in year 1 and {pct(r2)} in year 2. The client tripled the "
            "invested amount at the start of year 2. The annualized time-weighted return is closest to:",
            pct(twr), pct((r1 + r2) / 2), pct((r1 + 3 * r2) / 4),
            f"Time-weighted return ignores flows: sqrt((1{r1:+.2f})(1{r2:+.2f})) - 1 = {pct(twr)}.")


# ---------------------------------------------------------------- economics
@gen("econ")
def cross_rate(r):
    usd_eur, jpy_usd = r.randrange(105, 126) / 100, r.randrange(13000, 16001) / 100
    x = jpy_usd * usd_eur
    return (f"The quotes are USD/EUR {usd_eur:.4f} (USD per EUR) and JPY/USD {jpy_usd:.2f} (JPY per USD). "
            "The JPY/EUR cross rate is closest to:",
            f"{x:.2f}", f"{jpy_usd / usd_eur:.2f}", f"{jpy_usd:.2f}",
            f"JPY/EUR = JPY/USD x USD/EUR = {jpy_usd:.2f} x {usd_eur:.4f} = {x:.2f}.")


@gen("econ")
def price_elasticity(r):
    p0, q0 = r.randrange(20, 61), r.randrange(10, 41) * 100
    dp, dq = r.randrange(5, 16) / 100, r.randrange(18, 41) / 100
    e = -dq / dp
    return (f"When price rises {pct(dp)} from ${p0}, quantity demanded falls {pct(dq)} from {q0:,} units. "
            "Own-price elasticity of demand is closest to:",
            f"{e:.2f}", f"{-dp / dq:.2f}", f"{-(dq * q0) / (dp * p0):.2f}",
            f"Elasticity = %change in quantity / %change in price = -{dq:.2f}/{dp:.2f} = {e:.2f}.")


# ---------------------------------------------------------------- fsa
@gen("fsa")
def basic_eps(r):
    ni, pref, shares, new = r.randrange(20, 91) * 100000, r.randrange(2, 16) * 100000, r.randrange(10, 41) * 100000, r.randrange(2, 9) * 100000
    wavg = shares + new * 0.5
    eps = (ni - pref) / wavg
    return (f"Net income is {money(ni)} and preferred dividends are {money(pref)}. There were {shares:,} common "
            f"shares on 1 January and {new:,} more were issued on 1 July. Basic EPS is closest to:",
            money(eps), money(ni / wavg), money((ni - pref) / (shares + new)),
            f"({ni:,} - {pref:,}) / {wavg:,.0f} weighted shares = {money(eps)}.")


@gen("fsa")
def fifo_from_lifo(r):
    cogs, begin, end = r.randrange(40, 91) * 100, r.randrange(2, 9) * 100, r.randrange(10, 19) * 100
    fifo = cogs - (end - begin)
    return (f"A company using LIFO reports cost of goods sold of ${cogs:,} thousand. The LIFO reserve rose from "
            f"${begin:,} thousand to ${end:,} thousand. FIFO cost of goods sold (thousands) is closest to:",
            f"${fifo:,}", f"${cogs + (end - begin):,}", f"${cogs - end:,}",
            f"FIFO COGS = LIFO COGS - change in LIFO reserve = {cogs:,} - {end - begin:,} = {fifo:,}.")


@gen("fsa")
def double_declining(r):
    cost, salvage, life = r.randrange(20, 81) * 10000, r.randrange(2, 6) * 5000, r.choice([5, 8, 10])
    y1 = cost * 2 / life
    y2 = (cost - y1) * 2 / life
    return (f"Equipment costs {money(cost)}, has a salvage value of {money(salvage)} and a useful life of "
            f"{life} years. Under double-declining balance, year 2 depreciation is closest to:",
            money(y2), money(y1), money((cost - salvage - y1) * 2 / life),
            f"Year 1 = {money(y1)}; year 2 = ({money(cost)} - {money(y1)}) x 2/{life} = {money(y2)}. Salvage is not deducted up front.")


@gen("fsa")
def cfo_indirect(r):
    ni, dep, ar, inv, ap = (r.randrange(40, 91) * 10, r.randrange(8, 21) * 10, r.randrange(2, 8) * 10,
                            r.randrange(8, 13) * 10, r.randrange(13, 20) * 10)
    cfo = ni + dep - ar - inv + ap
    return (f"Net income is {ni}, depreciation {dep}, accounts receivable rose {ar}, inventory rose {inv} and "
            f"accounts payable rose {ap}. Cash flow from operations is closest to:",
            str(cfo), str(ni + dep + ar + inv - ap), str(ni - dep - ar - inv + ap),
            f"CFO = {ni} + {dep} - {ar} - {inv} + {ap} = {cfo}.")


@gen("fsa")
def dupont_roe(r):
    margin, turnover, lev = r.randrange(4, 16) / 100, r.randrange(6, 21) / 10, r.randrange(15, 31) / 10
    roe = margin * turnover * lev
    return (f"A company has a net profit margin of {pct(margin)}, asset turnover of {turnover:.1f} and "
            f"financial leverage (assets/equity) of {lev:.1f}. Return on equity is closest to:",
            pct(roe), pct(margin * turnover), pct(margin * turnover / lev),
            f"ROE = margin x turnover x leverage = {pct(roe)}.")


@gen("fsa")
def cash_conversion(r):
    dso, doh, dpo = r.randrange(30, 61), r.randrange(45, 91), r.randrange(20, 41)
    ccc = dso + doh - dpo
    return (f"Days of sales outstanding are {dso}, days of inventory on hand {doh} and days of payables {dpo}. "
            "The cash conversion cycle in days is:",
            str(ccc), str(dso + doh + dpo), str(doh - dso + dpo),
            f"CCC = DOH + DSO - days payable = {doh} + {dso} - {dpo} = {ccc}.")


# ---------------------------------------------------------------- corporate
@gen("corp")
def wacc(r):
    wd = r.randrange(20, 51) / 100
    kd, ke, t = r.randrange(5, 10) / 100, r.randrange(11, 17) / 100, r.choice([0.20, 0.25, 0.30])
    w = wd * kd * (1 - t) + (1 - wd) * ke
    return (f"A company is financed {pct(wd)} with debt and the rest with equity. Pre-tax cost of debt is {pct(kd)}, "
            f"cost of equity {pct(ke)} and the tax rate {pct(t)}. WACC is closest to:",
            pct(w), pct(wd * kd + (1 - wd) * ke), pct((wd * kd + (1 - wd) * ke) * (1 - t)),
            f"WACC = {wd:.2f} x {kd:.2f} x (1 - {t:.2f}) + {1 - wd:.2f} x {ke:.2f} = {pct(w)}.")


@gen("corp")
def npv(r):
    cost, cf, rate, n = r.randrange(30, 51) * 1000, r.randrange(12, 19) * 1000, r.randrange(8, 15) / 100, r.choice([4, 5])
    v = -cost + sum(cf / (1 + rate) ** t for t in range(1, n + 1))
    return (f"A project costs {money(cost)} today and returns {money(cf)} at the end of each of {n} years. "
            f"At a required return of {pct(rate)}, its NPV is closest to:",
            money(v), money(cf * n - cost), money(v + cost),
            f"NPV = sum of {money(cf)}/(1+{rate:.2f})^t for t=1..{n}, less {money(cost)} = {money(v)}.")


@gen("corp")
def operating_leverage(r):
    q, p, v, f = r.randrange(20, 41) * 1000, r.randrange(40, 61), r.randrange(15, 31), r.randrange(10, 21) * 10000
    cm = q * (p - v)
    dol = cm / (cm - f)
    return (f"A firm sells {q:,} units at ${p} each with variable cost ${v} per unit and fixed operating costs of "
            f"{money(f)}. Its degree of operating leverage is closest to:",
            f"{dol:.2f}", f"{(cm - f) / cm:.2f}", f"{q * p / (cm - f):.2f}",
            f"DOL = contribution margin / operating income = {cm:,} / {cm - f:,} = {dol:.2f}.")


# ---------------------------------------------------------------- equity
@gen("equity")
def gordon_growth(r):
    d0, g, k = r.randrange(100, 401) / 100, r.randrange(2, 7) / 100, r.randrange(9, 15) / 100
    v = d0 * (1 + g) / (k - g)
    return (f"A share just paid a dividend of {money(d0)}. Dividends grow at {pct(g)} forever and the required "
            f"return is {pct(k)}. Intrinsic value is closest to:",
            money(v), money(d0 / (k - g)), money(d0 * (1 + g) / k),
            f"V0 = D0(1+g)/(k-g) = {money(v)}.")


@gen("equity")
def justified_pe(r):
    payout, g, k = r.randrange(30, 71) / 100, r.randrange(3, 7) / 100, r.randrange(10, 14) / 100
    pe = payout / (k - g)
    return (f"A company has a payout ratio of {pct(payout)}, a constant growth rate of {pct(g)} and a required "
            f"return of {pct(k)}. Its justified forward P/E is closest to:",
            f"{pe:.2f}", f"{payout * (1 + g) / (k - g):.2f}", f"{(1 - payout) / (k - g):.2f}",
            f"Forward P/E = payout / (k - g) = {payout:.2f}/{k - g:.2f} = {pe:.2f}.")


@gen("equity")
def margin_call_price(r):
    p0, im, mm = r.randrange(30, 101), r.choice([0.50, 0.60]), r.choice([0.25, 0.30, 0.35])
    x = p0 * (1 - im) / (1 - mm)
    return (f"An investor buys a share at ${p0} on margin with initial margin of {pct(im)} and maintenance margin "
            f"of {pct(mm)}. Ignoring interest and dividends, a margin call occurs below a price closest to:",
            money(x), money(p0 * (1 - mm)), money(p0 * (1 - im) / (1 + mm)),
            f"P = P0(1 - initial)/(1 - maintenance) = {money(x)}.")


@gen("equity")
def price_weighted_index(r):
    a, b, c = r.randrange(20, 41), r.randrange(45, 71), r.randrange(80, 121)
    a1, b1, c1 = a + r.randrange(4, 9), b + r.randrange(1, 5), c - r.randrange(3, 10)
    pw = (a1 + b1 + c1) / (a + b + c) - 1
    ew = (a1 / a + b1 / b + c1 / c) / 3 - 1
    return (f"Three stocks move from ${a}, ${b} and ${c} to ${a1}, ${b1} and ${c1}. With no splits or dividends, "
            "the return of a price-weighted index of the three is closest to:",
            pct(pw), pct(ew), pct((a1 + b1 + c1 - a - b - c) / (a1 + b1 + c1)),
            f"Sum of prices: {a + b + c} to {a1 + b1 + c1}, a return of {pct(pw)}.")


# ---------------------------------------------------------------- fixed income
def price(coupon, ytm, n):
    return sum(coupon / (1 + ytm) ** t for t in range(1, n + 1)) + 100 / (1 + ytm) ** n


@gen("fixed_income")
def bond_price(r):
    c, y, n = r.randrange(3, 8), r.randrange(8, 12) / 100, r.randrange(4, 9)
    p = price(c, y, n)
    return (f"A {n}-year bond pays an annual coupon of {c:.2f}% and yields {pct(y)}. Its price per 100 of par is closest to:",
            f"{p:.2f}", f"{price(c, c / 100 - 0.01, n):.2f}", "100.00",
            f"Discounting the {n} coupons and par at {pct(y)} gives {p:.2f}; a coupon below yield means a discount.")


@gen("fixed_income")
def forward_rate(r):
    s1 = r.randrange(20, 51) / 1000
    s2 = s1 + r.randrange(4, 13) / 1000
    f = (1 + s2) ** 2 / (1 + s1) - 1
    return (f"The one-year spot rate is {pct(s1)} and the two-year spot rate is {pct(s2)}, annual compounding. "
            "The one-year rate one year forward is closest to:",
            pct(f), pct((s1 + s2) / 2), pct(s2 - s1),
            f"(1+{s2:.4f})^2 / (1+{s1:.4f}) - 1 = {pct(f)}.")


@gen("fixed_income")
def duration_price_change(r):
    d, cx, dy = r.randrange(40, 101) / 10, r.randrange(40, 121), r.choice([0.01, 0.015, 0.02])
    chg = -d * dy + 0.5 * cx * dy ** 2
    return (f"A bond has modified duration of {d:.1f} and convexity of {cx}. If its yield rises by {int(dy * 10000)} "
            "basis points, the estimated percentage price change is closest to:",
            pct(chg), pct(-d * dy), pct(-d * dy - 0.5 * cx * dy ** 2),
            f"-D x dy + 0.5 x C x dy^2 = {pct(chg)}.")


@gen("fixed_income")
def current_yield(r):
    c, p = r.randrange(4, 10), r.randrange(85, 96)
    return (f"A bond with a {c:.2f}% annual coupon trades at {p:.2f} per 100 of par. Its current yield is closest to:",
            pct(c / p), pct(c / 100), pct((c + (100 - p)) / p),
            f"Current yield = annual coupon / price = {c}/{p} = {pct(c / p)}.")


@gen("fixed_income")
def expected_loss(r):
    pd, rec, ead = r.randrange(1, 9) / 100, r.randrange(25, 66) / 100, r.randrange(5, 41) * 100000
    el = pd * (1 - rec) * ead
    return (f"Exposure is {money(ead)}, the annual probability of default {pct(pd)} and the recovery rate {pct(rec)}. "
            "Annual expected loss is closest to:",
            money(el), money(pd * rec * ead), money((1 - rec) * ead),
            f"Expected loss = PD x (1 - recovery) x exposure = {money(el)}.")


# ---------------------------------------------------------------- derivatives
@gen("derivatives")
def forward_price(r):
    s, rf, t = r.randrange(40, 201), r.randrange(3, 9) / 100, r.choice([0.25, 0.5, 0.75])
    f = s * (1 + rf) ** t
    return (f"An asset with no income or storage costs trades at ${s}. The annually compounded risk-free rate is "
            f"{pct(rf)}. The no-arbitrage forward price for delivery in {int(t * 12)} months is closest to:",
            money(f), money(s / (1 + rf) ** t), money(s * (1 + rf)),
            f"F = S(1+r)^T = {s} x {1 + rf:.2f}^{t} = {money(f)}.")


@gen("derivatives")
def put_call_parity(r):
    x = r.randrange(40, 101, 5)
    s, c = x + r.randrange(-4, 5), r.randrange(60, 121) / 10
    rf = r.randrange(3, 8) / 100
    p = c + x / (1 + rf) - s
    return (f"A one-year European call with exercise price ${x} costs {money(c)}. The stock trades at ${s} and the "
            f"risk-free rate is {pct(rf)}. The price of the matching European put is closest to:",
            money(p), money(c + s - x / (1 + rf)), money(c + x - s),
            f"p = c + X/(1+r) - S = {money(p)}.")


@gen("derivatives")
def option_profit(r):
    x, prem = r.randrange(40, 81, 5), r.randrange(2, 7)
    st = x + r.randrange(prem + 3, 21)
    return (f"An investor buys a call with exercise price ${x} for a premium of ${prem}. The underlying is ${st} at "
            "expiry. Profit per share is:",
            money(st - x - prem), money(st - x), money(st - x + prem),
            f"Profit = max(0, {st} - {x}) - {prem} = {st - x - prem}.")


# ---------------------------------------------------------------- alternatives
@gen("alts")
def hedge_fund_fees(r):
    aum, ret, mgmt, inc = r.randrange(10, 51) * 10, r.randrange(12, 31) / 100, r.choice([0.01, 0.015, 0.02]), r.choice([0.15, 0.20])
    end = aum * (1 + ret)
    fee = end * mgmt + (end - aum) * inc
    return (f"A fund starts the year with ${aum} million and earns a gross return of {pct(ret)}. It charges a "
            f"{pct(mgmt)} management fee on year-end assets and a {pct(inc)} incentive fee on gains, calculated "
            "independently. Total fees in millions are closest to:",
            f"${fee:.2f}", f"${aum * mgmt + (end - aum) * inc:.2f}", f"${end * mgmt + (end - aum - end * mgmt) * inc:.2f}",
            f"Management {end * mgmt:.2f} + incentive {(end - aum) * inc:.2f} = {fee:.2f}.")


@gen("alts")
def cap_rate(r):
    noi, cap = r.randrange(5, 31) * 100000, r.randrange(50, 91) / 1000
    v = noi / cap
    return (f"A property produces net operating income of {money(noi)} and comparable properties sell at a "
            f"capitalization rate of {pct(cap)}. Its value under direct capitalization is closest to:",
            money(v), money(noi * (1 + cap) / cap), money(noi / (cap + 0.02)),
            f"Value = NOI / cap rate = {money(v)}.")


# ---------------------------------------------------------------- portfolio
@gen("portfolio")
def capm(r):
    rf, beta, mkt = r.randrange(2, 6) / 100, r.randrange(6, 19) / 10, r.randrange(8, 14) / 100
    if beta == 1.0:
        beta = 1.2
    e = rf + beta * (mkt - rf)
    return (f"The risk-free rate is {pct(rf)}, the expected market return {pct(mkt)} and a stock's beta {beta:.1f}. "
            "Its CAPM required return is closest to:",
            pct(e), pct(rf + beta * mkt), pct(beta * (mkt - rf)),
            f"{pct(rf)} + {beta:.1f} x ({pct(mkt)} - {pct(rf)}) = {pct(e)}.")


@gen("portfolio")
def two_asset_risk(r):
    w, s1, s2, rho = r.randrange(30, 71) / 100, r.randrange(12, 23) / 100, r.randrange(24, 36) / 100, r.randrange(1, 6) / 10
    sd = ((w * s1) ** 2 + ((1 - w) * s2) ** 2 + 2 * w * (1 - w) * rho * s1 * s2) ** 0.5
    return (f"A portfolio holds {pct(w)} in asset A (standard deviation {pct(s1)}) and the rest in asset B "
            f"(standard deviation {pct(s2)}). Their correlation is {rho:.1f}. Portfolio standard deviation is closest to:",
            pct(sd), pct(w * s1 + (1 - w) * s2), pct(((w * s1) ** 2 + ((1 - w) * s2) ** 2) ** 0.5),
            f"Variance = w1^2 s1^2 + w2^2 s2^2 + 2 w1 w2 rho s1 s2; square root = {pct(sd)}.")


@gen("portfolio")
def sharpe(r):
    rp, rf, sd, beta = r.randrange(9, 18) / 100, r.randrange(2, 5) / 100, r.randrange(12, 26) / 100, r.randrange(7, 16) / 10
    s = (rp - rf) / sd
    return (f"A portfolio returned {pct(rp)} with standard deviation {pct(sd)} and beta {beta:.1f}. The risk-free "
            f"rate was {pct(rf)}. Its Sharpe ratio is closest to:",
            f"{s:.2f}", f"{rp / sd:.2f}", f"{(rp - rf) / beta:.2f}",
            f"Sharpe = (Rp - Rf)/standard deviation = {s:.2f}.")
