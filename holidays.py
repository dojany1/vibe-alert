# 한국 공휴일을 인터넷에서 받아오는 프로그램
# 다른 파일(main.py)에서도 함수를 가져다 쓸 수 있게 함수로 나눠 두었어요

from datetime import date  # 날짜를 다루는 도구

import requests  # 인터넷 주소에 요청을 보내는 도구

# 공휴일 정보를 알려주는 무료 API 주소 ({year} 자리에 연도가 들어가요, KR = 한국)
URL = "https://date.nager.at/api/v3/PublicHolidays/{year}/KR"


def get_holidays(year):
    """그 해의 한국 공휴일 목록을 [(날짜, 한국어 이름), ...] 모양으로 돌려줘요."""
    # API에 요청을 보내고 응답을 받아요 (10초 넘게 걸리면 포기)
    response = requests.get(URL.format(year=year), timeout=10)

    # 요청이 실패했으면(예: 404, 500 오류) 여기서 오류를 내요
    response.raise_for_status()

    holidays = []
    for holiday in response.json():
        # "2026-01-01" 같은 글자를 날짜로 바꿔요
        # 날짜로 바꿔야 날짜끼리 빼서 며칠 남았는지 계산할 수 있어요
        day = date.fromisoformat(holiday["date"])
        holidays.append((day, holiday["localName"]))

    # 혹시 순서가 섞여 있을 수 있으니 날짜 순서대로 정렬해서 돌려줘요
    return sorted(holidays)


def get_next_holiday(today=None):
    """오늘 다음으로 가장 가까운 공휴일을 (날짜, 이름, 남은 날수)로 돌려줘요.

    오늘이 공휴일이어도 오늘은 빼고, 내일부터 찾아요.
    """
    # 날짜를 따로 주지 않으면 오늘 날짜를 써요
    if today is None:
        today = date.today()

    # 올해 남은 공휴일이 없으면(예: 12월 26일 이후) 내년 공휴일에서 찾아요
    for year in (today.year, today.year + 1):
        for day, name in get_holidays(year):
            if day > today:
                days_left = (day - today).days  # 날짜끼리 빼면 며칠 차이인지 나와요
                return day, name, days_left

    # 올해와 내년 모두에서 찾지 못한 경우
    return None


def main():
    holidays = get_holidays(2026)

    print(f"2026년 한국 공휴일 ({len(holidays)}개)")
    print("-" * 30)

    # 공휴일을 하나씩 꺼내서 날짜와 한국어 이름을 출력해요
    for day, name in holidays:
        print(f"{day}  {name}")


# 이 파일을 직접 실행했을 때만 main()을 실행해요
# (main.py에서 가져다 쓸 때는 실행되지 않아요)
if __name__ == "__main__":
    main()
