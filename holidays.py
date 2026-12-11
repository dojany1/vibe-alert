# 2026년 한국 공휴일을 인터넷에서 받아와서 출력하는 프로그램

import requests  # 인터넷 주소에 요청을 보내는 도구

# 공휴일 정보를 알려주는 무료 API 주소 (연도 2026, 나라 KR = 한국)
URL = "https://date.nager.at/api/v3/PublicHolidays/2026/KR"


def main():
    # API에 요청을 보내고 응답을 받아요 (10초 넘게 걸리면 포기)
    response = requests.get(URL, timeout=10)

    # 요청이 실패했으면(예: 404, 500 오류) 여기서 오류를 내고 멈춰요
    response.raise_for_status()

    # 응답으로 받은 JSON 글자를 파이썬 목록(list)으로 바꿔요
    holidays = response.json()

    print(f"2026년 한국 공휴일 ({len(holidays)}개)")
    print("-" * 30)

    # 공휴일을 하나씩 꺼내서 날짜와 한국어 이름을 출력해요
    for holiday in holidays:
        date = holiday["date"]  # 날짜 (예: 2026-01-01)
        name = holiday["localName"]  # 한국어 이름 (예: 새해)
        print(f"{date}  {name}")


# 이 파일을 직접 실행했을 때만 main()을 실행해요
if __name__ == "__main__":
    main()
