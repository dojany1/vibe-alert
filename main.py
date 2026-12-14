# 날씨, 환율, 다음 공휴일을 한 화면에 보여주는 "아침 알리미" 프로그램
# 실행 방법: uv run main.py

import math  # 숫자가 정상적인 값인지 확인할 때 쓰는 도구
import os  # 환경 변수(컴퓨터에 저장된 설정 값)를 읽는 도구
from datetime import date  # 날짜를 다루는 도구

import requests  # 인터넷 요청 도구 (여기서는 오류 종류를 구분할 때만 써요)
from dotenv import load_dotenv  # .env 파일 내용을 환경 변수로 불러오는 도구

# 앞에서 만든 세 파일에서 필요한 함수를 가져와요
from exchange import format_date, get_exchange_rates
from holidays import get_next_holiday
from weather import ATTRIBUTION, WeatherError, get_weather

# 요일 이름 (월요일이 0번, 일요일이 6번이에요)
WEEKDAYS = "월화수목금토일"

# .env에 TARGET_USD_RATE가 없을 때 쓰는 기준 환율 (원)
DEFAULT_TARGET_USD_RATE = 1350


def korean_date(day):
    """날짜를 '2026년 12월 11일 금요일' 모양의 글자로 바꿔요."""
    weekday = WEEKDAYS[day.weekday()]
    return f"{day.year}년 {day.month}월 {day.day}일 {weekday}요일"


def won_text(amount):
    """금액을 쉼표가 들어간 글자로 바꿔요. 예: 1350 → '1,350', 1350.5 → '1,350.50'"""
    # 소수점 아래가 없으면 정수처럼, 있으면 소수점 둘째 자리까지 보여줘요
    if amount == int(amount):
        return f"{amount:,.0f}"
    return f"{amount:,.2f}"


def fetch(get_data):
    """get_data 함수로 정보를 가져와요.

    성공하면 (가져온 정보, None)을, 실패하면 (None, 오류)를 돌려줘요.
    실패해도 프로그램이 멈추지 않으니, 나머지 정보는 계속 가져올 수 있어요.
    """
    try:
        return get_data(), None
    except Exception as error:  # 어떤 오류든 여기서 붙잡아요
        return None, error


def friendly_error(error):
    """오류를 사람이 읽기 쉬운 안내 문구로 바꿔요.

    원래 오류 내용에는 긴 영어 설명이나 API 주소가 들어 있을 수 있어서
    그대로 보여주지 않고, 오류 종류에 맞는 짧은 안내만 보여줘요.
    """
    # 날씨 오류는 weather.py가 이미 안내 문구를 만들어 두었어요
    if isinstance(error, WeatherError):
        return str(error)
    # 인터넷 연결이 끊겼거나, 서버가 너무 늦게 답한 경우
    if isinstance(error, (requests.ConnectionError, requests.Timeout)):
        return "서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요."
    # 서버가 오류 번호(404, 500 등)로 답한 경우
    if isinstance(error, requests.HTTPError):
        return f"서버가 오류로 답했어요. (오류 {error.response.status_code})"
    # 그 밖의 예상하지 못한 오류
    return f"예상하지 못한 오류가 났어요. ({type(error).__name__})"


def error_lines(error):
    """정보를 가져오지 못했을 때 구역에 보여줄 줄들을 만들어요."""
    # ※ 기호는 윈도우 한국어 환경(cp949)에서도 깨지지 않고 출력돼요
    # 안내 문구가 여러 줄일 수 있어서 한 줄씩 나눠서 넣어요
    return ["※ 정보를 가져오지 못했어요."] + friendly_error(error).splitlines()


def weather_lines(weather, error):
    """[날씨] 구역에 보여줄 줄들을 만들어요."""
    if error is not None:
        return error_lines(error)
    return [
        f"서울: {weather['description']}",
        # :.1f → 소수점 첫째 자리까지 보여줘요
        f"기온: {weather['temp']:.1f}°C (체감 {weather['feels_like']:.1f}°C)",
        f"습도: {weather['humidity']}%",
        ATTRIBUTION,
    ]


def exchange_lines(rates, error):
    """[환율] 구역에 보여줄 줄들을 만들어요."""
    if error is not None:
        return error_lines(error)
    lines = []
    for code, name, unit, won, rate_date in rates:
        # :,.2f → 천 단위마다 쉼표를 넣고 소수점 둘째 자리까지 보여줘요
        lines.append(f"{unit} {code} ({name}) = {won:,.2f}원  [{format_date(rate_date)} 기준]")
    return lines


def holiday_lines(holiday, error):
    """[다음 공휴일] 구역에 보여줄 줄들을 만들어요."""
    if error is not None:
        return error_lines(error)
    if holiday is None:
        return ["다가오는 공휴일을 찾지 못했어요."]

    day, name, days_left = holiday
    return [
        f"{korean_date(day)} {name}",
        f"{days_left}일 남았어요 (D-{days_left})",
    ]


def get_target_usd_rate():
    """.env의 TARGET_USD_RATE에서 기준 환율을 읽어 (기준 환율, 안내 문구)로 돌려줘요.

    값이 없으면 기본값(1,350원)을 써요.
    값이 숫자가 아니면 기본값을 쓰고, 그 사실을 알려 주는 안내 문구도 함께 돌려줘요.
    안내할 내용이 없으면 안내 문구 자리는 None이에요.
    """
    # .env 파일을 읽어서 환경 변수로 등록해요
    load_dotenv()

    # 값을 꺼내요. 없으면 빈 글자("")가 돼요. strip()은 앞뒤 띄어쓰기를 지워요
    text = os.getenv("TARGET_USD_RATE", "").strip()
    if not text:
        return DEFAULT_TARGET_USD_RATE, None

    try:
        # "1,350"처럼 쉼표를 넣어 적어도 되도록 쉼표를 지우고 숫자로 바꿔요
        rate = float(text.replace(",", ""))
    except ValueError:
        rate = None

    # 숫자로 바꾸지 못했거나, 0 이하이거나, 정상적인 숫자가 아니면(예: nan) 기본값을 써요
    if rate is None or not math.isfinite(rate) or rate <= 0:
        notice = (
            "※ .env의 TARGET_USD_RATE가 올바른 숫자가 아니라서 "
            f"기본값 {won_text(DEFAULT_TARGET_USD_RATE)}원으로 확인했어요."
        )
        return DEFAULT_TARGET_USD_RATE, notice

    return rate, None


def alert_lines(weather, rates):
    """[알림] 구역에 보여줄 줄들을 만들어요.

    weather와 rates는 위에서 이미 가져온 정보예요. (가져오지 못했으면 None)
    같은 API를 두 번 부르지 않도록, 새로 요청하지 않고 그 정보를 그대로 써요.
    """
    alerts = []  # 알려 줄 내용
    notes = []  # 확인하지 못한 항목 등 참고 안내

    # 1) 환전 알림: 달러 환율이 기준 환율 이하인지 확인해요
    if rates is None:
        notes.append("※ 환율 정보가 없어서 환전 알림은 확인하지 못했어요.")
    else:
        target, notice = get_target_usd_rate()
        if notice is not None:
            notes.append(notice)
        for code, name, unit, won, rate_date in rates:
            # 달러는 1달러 기준이라 won이 곧 1달러가 몇 원인지예요
            if code == "USD" and won <= target:
                alerts.append(f"달러 환율이 {won_text(target)}원 이하입니다. 환전하기 좋은 때입니다!")

    # 2) 우산 알림: 날씨 설명에 "비"나 "눈"이 들어 있는지 확인해요
    if weather is None:
        notes.append("※ 날씨 정보가 없어서 우산 알림은 확인하지 못했어요.")
    elif "비" in weather["description"] or "눈" in weather["description"]:
        alerts.append("우산을 챙기세요!")

    if not alerts:
        alerts.append("지금은 알릴 내용이 없어요.")

    return alerts + notes


def show_section(title, lines):
    """구역 제목과 내용 줄들을 보여줘요."""
    print(f"[{title}]")
    for line in lines:
        print(f"  {line}")
    print()  # 구역 사이에 빈 줄을 넣어요


def main():
    print(f"=== 아침 알리미 ({korean_date(date.today())}) ===")
    print()

    # 1) 정보를 먼저 한 번씩만 가져와요.
    #    하나가 실패해도 오류만 기억해 두고, 나머지는 계속 가져와요.
    weather, weather_error = fetch(get_weather)
    rates, rates_error = fetch(get_exchange_rates)
    holiday, holiday_error = fetch(get_next_holiday)

    # 2) 가져온 정보로 구역을 차례대로 보여줘요
    show_section("날씨", weather_lines(weather, weather_error))
    show_section("환율", exchange_lines(rates, rates_error))
    show_section("다음 공휴일", holiday_lines(holiday, holiday_error))
    show_section("알림", alert_lines(weather, rates))


# 이 파일을 직접 실행했을 때만 main()을 실행해요
if __name__ == "__main__":
    main()
