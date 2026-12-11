# 날씨, 환율, 다음 공휴일을 한 화면에 보여주는 "아침 알리미" 프로그램
# 실행 방법: uv run main.py

from datetime import date  # 날짜를 다루는 도구

import requests  # 인터넷 요청 도구 (여기서는 오류 종류를 구분할 때만 써요)

# 앞에서 만든 세 파일에서 필요한 함수를 가져와요
from exchange import format_date, get_exchange_rates
from holidays import get_next_holiday
from weather import ATTRIBUTION, WeatherError, get_weather

# 요일 이름 (월요일이 0번, 일요일이 6번이에요)
WEEKDAYS = "월화수목금토일"


def korean_date(day):
    """날짜를 '2026년 12월 11일 금요일' 모양의 글자로 바꿔요."""
    weekday = WEEKDAYS[day.weekday()]
    return f"{day.year}년 {day.month}월 {day.day}일 {weekday}요일"


def weather_lines():
    """[날씨] 구역에 보여줄 줄들을 만들어요."""
    weather = get_weather()
    return [
        f"서울: {weather['description']}",
        # :.1f → 소수점 첫째 자리까지 보여줘요
        f"기온: {weather['temp']:.1f}°C (체감 {weather['feels_like']:.1f}°C)",
        f"습도: {weather['humidity']}%",
        ATTRIBUTION,
    ]


def exchange_lines():
    """[환율] 구역에 보여줄 줄들을 만들어요."""
    lines = []
    for code, name, unit, won, rate_date in get_exchange_rates():
        # :,.2f → 천 단위마다 쉼표를 넣고 소수점 둘째 자리까지 보여줘요
        lines.append(f"{unit} {code} ({name}) = {won:,.2f}원  [{format_date(rate_date)} 기준]")
    return lines


def holiday_lines():
    """[다음 공휴일] 구역에 보여줄 줄들을 만들어요."""
    result = get_next_holiday()
    if result is None:
        return ["다가오는 공휴일을 찾지 못했어요."]

    day, name, days_left = result
    return [
        f"{korean_date(day)} {name}",
        f"{days_left}일 남았어요 (D-{days_left})",
    ]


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


def show_section(title, make_lines):
    """구역 제목을 보여주고, make_lines 함수로 내용을 만들어서 보여줘요.

    내용을 만들다 실패해도 프로그램을 멈추지 않고 안내 문구만 보여줘요.
    그래서 API 하나가 실패해도 나머지 구역은 정상적으로 나와요.
    """
    print(f"[{title}]")
    try:
        lines = make_lines()
    except Exception as error:  # 어떤 오류든 여기서 붙잡아요
        # ※ 기호는 윈도우 한국어 환경(cp949)에서도 깨지지 않고 출력돼요
        lines = ["※ 정보를 가져오지 못했어요."]
        # 안내 문구가 여러 줄일 수 있어서 한 줄씩 나눠서 넣어요
        lines += friendly_error(error).splitlines()

    for line in lines:
        print(f"  {line}")
    print()  # 구역 사이에 빈 줄을 넣어요


def main():
    print(f"=== 아침 알리미 ({korean_date(date.today())}) ===")
    print()

    # 구역 제목과 그 내용을 만드는 함수를 짝지어서 차례대로 보여줘요
    show_section("날씨", weather_lines)
    show_section("환율", exchange_lines)
    show_section("다음 공휴일", holiday_lines)


# 이 파일을 직접 실행했을 때만 main()을 실행해요
if __name__ == "__main__":
    main()
