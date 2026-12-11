# 아침 알리미

서울의 날씨, 원화 환율, 다음 공휴일을 한 화면에 보여주는 파이썬 프로그램이에요.
바이브코딩(AI와 대화하며 코딩하기) 실습으로 만든 예제예요.

```
=== 아침 알리미 (2026년 12월 11일 금요일) ===

[날씨]
  서울: 튼구름
  기온: 4.8°C (체감 3.0°C)
  습도: 75%
  날씨 정보 제공: OpenWeather (https://openweathermap.org)

[환율]
  1 USD (미국 달러) = 1,322.37원  [12월 11일 기준]
  1 EUR (유로) = 1,435.42원  [12월 11일 기준]
  100 JPY (일본 엔) = 819.89원  [12월 11일 기준]

[다음 공휴일]
  2026년 12월 25일 금요일 크리스마스
  14일 남았어요 (D-14)
```

API 하나가 실패해도 나머지 정보는 그대로 보여줘요. 예를 들어 날씨 API 키가 없으면 날씨 자리에만 안내 문구가 나오고, 환율과 공휴일은 정상으로 나와요.

## 준비물

- [uv](https://docs.astral.sh/uv/): 파이썬 버전과 패키지를 관리하는 도구예요. 파이썬 3.13이 없으면 uv가 알아서 설치해 줘요.
- OpenWeather API 키(무료): 날씨를 보려면 필요해요. [openweathermap.org](https://openweathermap.org)에 가입한 뒤 [API keys 페이지](https://home.openweathermap.org/api_keys)에서 확인할 수 있어요. 환율과 공휴일은 키가 없어도 돼요.

## 실행 방법

### 1. 코드 받기

```
git clone https://github.com/dojany1/alert.git
cd alert
```

### 2. API 키 넣기

`.env.example`을 복사해서 `.env` 파일을 만들어요.

```
# Windows PowerShell
Copy-Item .env.example .env

# macOS, Linux
cp .env.example .env
```

`.env`를 열고 `=` 바로 뒤에 키를 붙여 넣어요. 띄어쓰기나 따옴표는 넣지 마세요.

```
OPENWEATHER_API_KEY=여기에키붙여넣기
```

> 키를 막 만들었다면 쓸 수 있게 되기까지 최대 2시간 걸릴 수 있어요.

### 3. 실행하기

```
uv run main.py
```

처음 실행할 때 uv가 필요한 패키지(`requests`, `python-dotenv`)를 자동으로 설치해요.

각 정보만 따로 보고 싶으면 이렇게 실행해요.

```
uv run weather.py    # 서울 현재 날씨
uv run exchange.py   # 달러, 유로, 100엔 환율
uv run holidays.py   # 2026년 한국 공휴일 전체 목록
```

## 파일 구성

| 파일 | 하는 일 |
| --- | --- |
| `main.py` | 날씨, 환율, 다음 공휴일을 모아서 한 화면에 보여줘요 |
| `weather.py` | 서울의 현재 날씨(설명, 기온, 체감 온도, 습도)를 가져와요 |
| `exchange.py` | 달러, 유로, 엔화가 각각 몇 원인지 가져와요 (엔화는 100엔 기준) |
| `holidays.py` | 한국 공휴일 목록을 가져오고, 다음 공휴일까지 며칠 남았는지 계산해요 |
| `.env.example` | `.env` 파일을 어떻게 채우는지 보여주는 예시예요 |
| `CLAUDE.md` | AI(Claude Code)에게 알려 주는 이 프로젝트의 작업 규칙이에요 |

## 사용한 API

| 정보 | API | API 키 |
| --- | --- | --- |
| 날씨 | [OpenWeather Current Weather](https://openweathermap.org/current) | 필요 (무료) |
| 환율 | [Frankfurter](https://frankfurter.dev) | 필요 없음 |
| 공휴일 | [Nager.Date](https://date.nager.at) | 필요 없음 |

## 알아두면 좋은 점

- **API 키는 `.env`에만 넣어 주세요.** `.env`는 `.gitignore`에 등록되어 있어서 GitHub에 올라가지 않아요. 키를 코드나 `.env.example`에 쓰면 다른 사람도 볼 수 있게 돼요.
- **환율은 은행 창구 가격과 달라요.** 여러 나라 중앙은행이 발표한 기준 환율을 바탕으로 계산한 값이라, 은행에서 실제로 돈을 바꿀 때의 가격과는 조금 차이가 있어요.
- **공휴일은 실제로 쉬는 날 기준이에요.** 원래 날짜가 주말이면 대체공휴일 날짜로 나와요. 예를 들어 2026년 광복절(8월 15일, 토요일)은 8월 17일로 나와요.
- **날씨 정보의 출처를 표시해요.** OpenWeather 무료 요금제는 출처 표시가 필수라서 화면에 "날씨 정보 제공: OpenWeather"를 함께 보여줘요.
