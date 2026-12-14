"""
소켓으로 http://localhost:8000 에 GET 요청을 보내고, 서버의 응답을 그대로 출력하는 클라이언트
- 실행 방법: uv run mini_webclient.py
- 먼저 다른 터미널에서 uv run mini_webserver.py 로 서버를 켜 두세요.
"""

import socket


def main():
    # 1) 서버(localhost의 8000번 포트)에 연결하기
    with socket.create_connection(("localhost", 8000)) as sock:
        # 2) HTTP 규칙에 맞는 GET 요청 보내기
        #    줄 끝은 \r\n, 마지막 빈 줄(\r\n\r\n)은 "요청 끝"이라는 표시
        request = "GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n"
        sock.sendall(request.encode("ascii"))

        # 3) 서버가 연결을 끊을 때까지 응답을 모두 받기
        response = b""
        while True:
            data = sock.recv(4096)  # 한 번에 최대 4096바이트씩 받기
            if not data:  # 빈 데이터가 오면 서버가 연결을 끊은 것
                break
            response += data

    # 4) 받은 응답(헤더 + 본문)을 손대지 않고 그대로 출력하기
    print(response.decode("utf-8"))


if __name__ == "__main__":
    main()
