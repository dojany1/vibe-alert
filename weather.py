# 서울의 현재 날씨를 OpenWeather API에서 받아와서 출력하는 프로그램
# API 키는 코드에 쓰지 않고 .env 파일의 OPENWEATHER_API_KEY에서 읽어와요

import os  # 환경 변수(컴퓨터에 저장된 설정 값)를 읽는 도구
import sys  # 프로그램을 중간에 끝낼 때 쓰는 도구

import requests  # 인터넷 주소에 요청을 보내는 도구
from dotenv import load_dotenv  # .env 파일 내용을 환경 변수로 불러오는 도구

# 현재 날씨 API 주소
URL = "https://api.openweathermap.org/data/2.5/weather"

# 서울의 위도와 경도 (도시 이름 검색은 더 이상 관리되지 않아서 좌표로 요청해요)
SEOUL_LAT = 37.5665
SEOUL_LON = 126.9780


def get_api_key():
    """.env 파일에서 API 키를 읽어와요. 없으면 안내 문구를 보여주고 끝내요."""
    # .env 파일을 읽어서 환경 변수로 등록해요
    load_dotenv()

    # 키를 꺼내요. 없으면 빈 글자("")가 돼요. strip()은 앞뒤 띄어쓰기를 지워요
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()

    if not api_key:
        print("API 키가 없어요.")
        print(".env 파일을 열고 아래처럼 = 뒤에 OpenWeather API 키를 넣어 주세요.")
        print("  OPENWEATHER_API_KEY=여기에키붙여넣기")
        print("키는 https://home.openweathermap.org/api_keys 에서 확인할 수 있어요.")
        sys.exit(1)  # 프로그램을 여기서 끝내요

    return api_key


def get_weather(api_key):
    """서울의 현재 날씨 정보를 받아와요."""
    params = {
        "lat": SEOUL_LAT,
        "lon": SEOUL_LON,
        "appid": api_key,  # API 키
        "units": "metric",  # 온도를 섭씨(°C)로 받아요
        "lang": "kr",  # 날씨 설명을 한국어로 받아요 (ko가 아니라 kr이에요)
    }

    try:
        # API에 요청을 보내요 (10초 넘게 걸리면 포기)
        response = requests.get(URL, params=params, timeout=10)
    except requests.RequestException:
        # 인터넷 연결 문제 등으로 요청 자체가 실패한 경우
        # (오류 내용에 API 키가 든 주소가 섞여 있을 수 있어서 그대로 출력하지 않아요)
        print("날씨 서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
        sys.exit(1)

    # 401 = 키가 틀렸거나 아직 활성화되지 않은 경우
    if response.status_code == 401:
        print("API 키가 올바르지 않아요. (오류 401)")
        print("- .env에 넣은 키에 오타나 띄어쓰기가 없는지 확인해 주세요.")
        print("- 키를 막 만들었다면 활성화까지 최대 2시간 걸릴 수 있어요.")
        sys.exit(1)

    # 429 = 너무 자주 요청한 경우
    if response.status_code == 429:
        print("요청을 너무 많이 보냈어요. 잠시 후 다시 시도해 주세요. (오류 429)")
        sys.exit(1)

    # 그 밖의 오류
    if response.status_code != 200:
        print(f"날씨 정보를 가져오지 못했어요. (오류 {response.status_code})")
        sys.exit(1)

    # 응답으로 받은 JSON 글자를 파이썬 사전(dict)으로 바꿔요
    return response.json()


def main():
    api_key = get_api_key()
    data = get_weather(api_key)

    # 응답에서 필요한 값만 꺼내요
    description = data["weather"][0]["description"]  # 날씨 설명 (예: 맑음)
    temp = data["main"]["temp"]  # 기온
    feels_like = data["main"]["feels_like"]  # 체감 온도
    humidity = data["main"]["humidity"]  # 습도 (%)

    print("서울의 현재 날씨")
    print("-" * 25)
    print(f"날씨: {description}")
    # :.1f → 소수점 첫째 자리까지 보여줘요
    print(f"기온: {temp:.1f}°C")
    print(f"체감 온도: {feels_like:.1f}°C")
    print(f"습도: {humidity}%")
    print()
    # 무료 요금제는 출처 표시가 필수라서 함께 보여줘요
    print("날씨 정보 제공: OpenWeather (https://openweathermap.org)")


# 이 파일을 직접 실행했을 때만 main()을 실행해요
if __name__ == "__main__":
    main()
