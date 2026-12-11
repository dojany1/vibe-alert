# 미국 달러, 유로, 일본 엔이 각각 몇 원인지 인터넷에서 받아오는 프로그램
# 환율 정보는 Frankfurter API(https://frankfurter.dev)에서 가져와요 (API 키 필요 없음)
# 다른 파일(main.py)에서도 함수를 가져다 쓸 수 있게 함수로 나눠 두었어요

import requests  # 인터넷 주소에 요청을 보내는 도구

# 환율 API 주소 (v2가 최신 버전이에요)
URL = "https://api.frankfurter.dev/v2/rates"

# 가져올 통화 목록: (통화 코드, 한국어 이름, 몇 단위 기준으로 보여줄지)
# 엔화는 우리나라에서 보통 100엔 기준으로 말하니까 100으로 정해요
CURRENCIES = [
    ("USD", "미국 달러", 1),
    ("EUR", "유로", 1),
    ("JPY", "일본 엔", 100),
]


def get_rate(currency):
    """통화 1단위가 몇 원인지와 기준 날짜를 돌려줘요."""
    # base=기준 통화, quotes=바꿀 통화 (여기서는 원화 KRW)
    params = {"base": currency, "quotes": "KRW"}

    # API에 요청을 보내요 (10초 넘게 걸리면 포기)
    response = requests.get(URL, params=params, timeout=10)

    # 요청이 실패했으면 여기서 오류를 내요
    response.raise_for_status()

    # 응답은 목록 모양이에요. 예: [{"date": "2026-12-11", "base": "USD", "quote": "KRW", "rate": 1322.4}]
    # 원화 하나만 요청했으니 첫 번째 항목만 꺼내요
    data = response.json()[0]
    return data["rate"], data["date"]


def get_exchange_rates():
    """달러, 유로, 엔화 환율을 한꺼번에 목록으로 돌려줘요.

    목록의 각 항목: (통화 코드, 한국어 이름, 기준 단위, 원화 금액, 기준 날짜)
    """
    results = []
    for code, name, unit in CURRENCIES:
        rate, date = get_rate(code)
        # 1단위 환율에 기준 단위(엔화는 100)를 곱해요
        won = rate * unit
        results.append((code, name, unit, won, date))
    return results


def format_date(date_text):
    """'2026-12-11' 같은 날짜를 '12월 11일'로 바꿔요."""
    year, month, day = date_text.split("-")
    # int()로 숫자로 바꾸면 '01' 같은 앞자리 0이 사라져요
    return f"{int(month)}월 {int(day)}일"


def main():
    print("오늘의 원화 환율")
    print("-" * 35)

    for code, name, unit, won, date in get_exchange_rates():
        # :,.2f → 천 단위마다 쉼표를 넣고 소수점 둘째 자리까지 보여줘요
        print(f"{unit} {code} ({name}) = {won:,.2f}원  [{format_date(date)} 기준]")


# 이 파일을 직접 실행했을 때만 main()을 실행해요
# (main.py에서 가져다 쓸 때는 실행되지 않아요)
if __name__ == "__main__":
    main()
