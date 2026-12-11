# 서울의 현재 날씨를 OpenWeather API에서 받아오는 프로그램
# API 키는 코드에 쓰지 않고 .env 파일의 OPENWEATHER_API_KEY에서 읽어와요
# 다른 파일(main.py)에서도 함수를 가져다 쓸 수 있게 함수로 나눠 두었어요

import os  # 환경 변수(컴퓨터에 저장된 설정 값)를 읽는 도구
import sys  # 프로그램을 중간에 끝낼 때 쓰는 도구

import requests  # 인터넷 주소에 요청을 보내는 도구
from dotenv import load_dotenv  # .env 파일 내용을 환경 변수로 불러오는 도구

# 현재 날씨 API 주소
URL = "https://api.openweathermap.org/data/2.5/weather"

# 서울의 위도와 경도 (도시 이름 검색은 더 이상 관리되지 않아서 좌표로 요청해요)
SEOUL_LAT = 37.5665
SEOUL_LON = 126.9780

# 무료 요금제는 출처 표시가 필수예요
ATTRIBUTION = "날씨 정보 제공: OpenWeather (https://openweathermap.org)"


class WeatherError(Exception):
    """날씨를 가져오다 실패했을 때 쓰는 오류예요.

    오류 내용에는 사람이 읽기 쉬운 안내 문구만 넣고, API 키는 절대 넣지 않아요.
    """


def get_api_key():
    """.env 파일에서 API 키를 읽어와요. 없으면 WeatherError를 내요."""
    # .env 파일을 읽어서 환경 변수로 등록해요
    load_dotenv()

    # 키를 꺼내요. 없으면 빈 글자("")가 돼요. strip()은 앞뒤 띄어쓰기를 지워요
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()

    if not api_key:
        raise WeatherError(
            "API 키가 없어요. .env 파일의 OPENWEATHER_API_KEY= 뒤에 키를 넣어 주세요.\n"
            "키는 https://home.openweathermap.org/api_keys 에서 확인할 수 있어요."
        )

    return api_key


def get_weather():
    """서울의 현재 날씨를 사전(dict) 모양으로 돌려줘요.

    예: {"description": "맑음", "temp": 4.8, "feels_like": 3.0, "humidity": 75}
    실패하면 WeatherError를 내요.
    """
    params = {
        "lat": SEOUL_LAT,
        "lon": SEOUL_LON,
        "appid": get_api_key(),  # API 키
        "units": "metric",  # 온도를 섭씨(°C)로 받아요
        "lang": "kr",  # 날씨 설명을 한국어로 받아요 (ko가 아니라 kr이에요)
    }

    try:
        # API에 요청을 보내요 (10초 넘게 걸리면 포기)
        response = requests.get(URL, params=params, timeout=10)
    except requests.RequestException:
        # 인터넷 연결 문제 등으로 요청 자체가 실패한 경우
        # 원래 오류 내용에는 API 키가 든 주소가 섞여 있을 수 있어서,
        # 그 내용은 버리고(from None) 안내 문구만 담아서 다시 오류를 내요
        raise WeatherError("날씨 서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.") from None

    # 401 = 키가 틀렸거나 아직 활성화되지 않은 경우
    if response.status_code == 401:
        raise WeatherError(
            "API 키가 올바르지 않아요. (오류 401)\n"
            ".env에 넣은 키에 오타가 없는지 확인해 주세요. "
            "키를 막 만들었다면 활성화까지 최대 2시간 걸릴 수 있어요."
        )

    # 429 = 너무 자주 요청한 경우
    if response.status_code == 429:
        raise WeatherError("요청을 너무 많이 보냈어요. 잠시 후 다시 시도해 주세요. (오류 429)")

    # 그 밖의 오류
    if response.status_code != 200:
        raise WeatherError(f"날씨 정보를 가져오지 못했어요. (오류 {response.status_code})")

    # 응답으로 받은 JSON 글자를 파이썬 사전(dict)으로 바꾸고, 필요한 값만 꺼내요
    data = response.json()
    return {
        "description": data["weather"][0]["description"],  # 날씨 설명 (예: 맑음)
        "temp": data["main"]["temp"],  # 기온
        "feels_like": data["main"]["feels_like"],  # 체감 온도
        "humidity": data["main"]["humidity"],  # 습도 (%)
    }


def main():
    try:
        weather = get_weather()
    except WeatherError as error:
        # 실패하면 안내 문구를 보여주고 프로그램을 끝내요
        print(error)
        sys.exit(1)

    print("서울의 현재 날씨")
    print("-" * 25)
    print(f"날씨: {weather['description']}")
    # :.1f → 소수점 첫째 자리까지 보여줘요
    print(f"기온: {weather['temp']:.1f}°C")
    print(f"체감 온도: {weather['feels_like']:.1f}°C")
    print(f"습도: {weather['humidity']}%")
    print()
    print(ATTRIBUTION)


# 이 파일을 직접 실행했을 때만 main()을 실행해요
# (main.py에서 가져다 쓸 때는 실행되지 않아요)
if __name__ == "__main__":
    main()
