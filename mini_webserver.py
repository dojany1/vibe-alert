"""
아주 간단한 웹 서버 예제
- 브라우저에서 http://localhost:8000 에 접속하면 인사 문구를 돌려줍니다.
- 파이썬에 기본으로 들어 있는 http.server 모듈만 사용하므로 따로 설치할 패키지가 없습니다.
- 실행 방법: uv run mini_webserver.py
- 종료 방법: 터미널에서 Ctrl + C
"""

from http.server import BaseHTTPRequestHandler, HTTPServer

# 서버가 사용할 주소와 포트 번호
HOST = "localhost"  # 내 컴퓨터에서만 접속 가능
PORT = 8000  # 브라우저 주소창에 :8000 으로 붙는 번호

# 응답으로 보낼 문구
MESSAGE = "안녕하세요! 미니 웹서버가 잘 동작하고 있어요."


class SimpleHandler(BaseHTTPRequestHandler):
    """요청이 들어올 때마다 어떻게 응답할지 정하는 클래스"""

    def do_GET(self):
        """GET 요청(브라우저로 주소에 접속하는 것)이 오면 실행되는 함수"""
        # 보낼 문구를 바이트로 바꿉니다. (한글이 깨지지 않도록 UTF-8 사용)
        body = MESSAGE.encode("utf-8")

        # 1) 상태 코드: 200은 "성공"이라는 뜻
        self.send_response(200)
        # 2) 헤더: 어떤 종류의 데이터인지, 길이는 얼마인지 알려 줌
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        # 3) 본문: 실제 문구를 보냄
        self.wfile.write(body)


def main():
    # 서버를 만들고 요청을 계속 기다립니다.
    server = HTTPServer((HOST, PORT), SimpleHandler)
    print(f"서버 시작! 브라우저에서 http://{HOST}:{PORT} 에 접속해 보세요. (종료: Ctrl + C)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        # Ctrl + C 를 누르면 여기로 와서 깔끔하게 종료합니다.
        print("\n서버를 종료합니다.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
