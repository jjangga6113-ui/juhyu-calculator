"""index.html 계산 로직 검증 (같은 수식을 파이썬으로 옮겨 확인)."""

MIN_WAGE = {"2026": {"hourly": 10320, "monthly": 2156880}, "2027": {"hourly": 10700, "monthly": 2236300}}
RATE = {
    "pension": 0.0475, "pension2027": 0.05, "healthTotal": 0.0719,
    "ltcRatio": 0.9448 / 7.19, "employment": 0.009,
    "pensionBaseMin": 410000, "pensionBaseMax": 6590000,
    "healthMinPremium": 10080, "healthMinBase": 280390,
}
WEEKLY_WEEKS = 4.3452

import math

def floor10(n):
    # 부동소수 오차로 10원이 깎이지 않도록 원 단위 반올림 후 10원 미만 버림
    return math.floor(round(n) / 10) * 10

def holiday_hours_for(w):
    if w < 15:
        return 0
    return 8 if w >= 40 else (w / 40) * 8

def insurance_for(monthly, year):
    rate = RATE["pension2027"] if year == "2027" else RATE["pension"]
    base = min(max(monthly, RATE["pensionBaseMin"]), RATE["pensionBaseMax"])
    pension = floor10(base * rate)
    health = RATE["healthMinPremium"] if monthly < RATE["healthMinBase"] else floor10(monthly * RATE["healthTotal"] / 2)
    ltc = floor10(health * RATE["ltcRatio"])
    emp = floor10(monthly * RATE["employment"])
    return {"pension": pension, "health": health, "ltc": ltc, "employment": emp,
            "total": pension + health + ltc + emp}

def calc(wage, weekly, year, perfect=True):
    hol_h = holiday_hours_for(weekly) if perfect else 0
    holiday_pay = hol_h * wage
    weekly_total = weekly * wage + holiday_pay
    monthly_hours = 209 if weekly >= 40 else (weekly + hol_h) * WEEKLY_WEEKS
    monthly = monthly_hours * wage
    return {"hol_h": hol_h, "holiday_pay": holiday_pay, "weekly_total": weekly_total,
            "monthly_hours": monthly_hours, "monthly": monthly, "ins": insurance_for(monthly, year)}

fails = 0
def ok(label, got, want):
    global fails
    good = abs(got - want) < 1e-6
    if not good:
        fails += 1
    print(("PASS " if good else "FAIL ") + f"{label}: got {got}" + ("" if good else f" / want {want}"))

r = calc(10320, 40, "2026")
ok("2026 40h 월급", r["monthly"], 2156880)
ok("2026 40h 주휴수당", r["holiday_pay"], 82560)
ok("2026 40h 주급", r["weekly_total"], 495360)

r = calc(10320, 20, "2026")
ok("20h 주휴수당", r["holiday_pay"], 41280)
ok("20h 주급", r["weekly_total"], 247680)
print("   20h 월급:", round(r["monthly"]), "4대보험:", r["ins"]["total"], "공제후:", round(r["monthly"]) - r["ins"]["total"])

ok("14.9h 주휴수당", calc(10320, 14.9, "2026")["holiday_pay"], 0)
ok("15h 주휴수당", calc(10320, 15, "2026")["holiday_pay"], 30960)
ok("25h 주휴수당", calc(10320, 25, "2026")["holiday_pay"], 51600)
ok("30h 주휴수당", calc(10320, 30, "2026")["holiday_pay"], 61920)

r = calc(10700, 40, "2027")
ok("2027 40h 월급", r["monthly"], 2236300)
ok("2027 40h 주휴수당", r["holiday_pay"], 85600)

ok("4대보험 200만 합계", insurance_for(2000000, "2026")["total"], 194340)
ok("4대보험 300만 합계", insurance_for(3000000, "2026")["total"], 291520)
ok("4대보험 300만 국민연금", insurance_for(3000000, "2026")["pension"], 142500)
ok("4대보험 300만 장기요양", insurance_for(3000000, "2026")["ltc"], 14170)
ok("국민연금 상한(800만)", insurance_for(8000000, "2026")["pension"], 313020)
ok("국민연금 하한(20만)", insurance_for(200000, "2026")["pension"], 19470)
ok("결근 주 주휴수당", calc(10320, 20, "2026", False)["holiday_pay"], 0)

print("\nFAILS:", fails)
