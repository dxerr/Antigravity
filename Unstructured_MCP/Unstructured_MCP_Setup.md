# Unstructured 기반 Document Loader MCP 서버 로컬 구축 개요

본 문서는 Antigravity 에코시스템 내부에 **Unstructured Document Loader MCP 서버**를 구축하고 연동한 방법을 상세히 기록한 가이드입니다. 

## 1. 아키텍처 개요
- **목적:** 텍스트가 없는 스캔본(PDF), 복잡한 레이아웃의 DOCX/PPTX, 및 이미지 속 글자(OCR)를 외부 API 비용 없이 로컬에서 완벽히 추출하고 변환하기 위함
- **기반 시스템:** 
  - Host OS: Windows & WSL (Ubuntu 기반)
  - Containerization: Docker Engine (보안 취약점 CVE-2026-34040 조치 완료 버전)
  - Base Image: `quay.io/unstructured-io/unstructured:latest` (Poppler, Tesseract-OCR 내장)
  - MCP Framework: `mcp.server.fastmcp` (Python)
- **통신 방식:** 표준 입출력(stdio)을 활용한 JSON-RPC 통신

## 2. 구동 파일 구성
해당 구축은 게임 프로젝트 구조 오염을 방지하기 위해, 사용자 지침에 따라 분리된 `C:\wz\Antigravity` 경로에 구축되었습니다.

### 2.1. mcp_unstructured_server.py
```python
import os
import logging
from mcp.server.fastmcp import FastMCP
from unstructured.partition.auto import partition

# Tesseract 및 패키지 충돌 로그가 MCP stdio를 방해하지 않도록 Mute
logging.getLogger("unstructured").setLevel(logging.ERROR)

mcp = FastMCP("Unstructured Document Loader")

@mcp.tool()
def parse_document(file_path: str) -> str:
    """PDF, DOCX, Image 파일을 받아서 텍스트와 요소를 분리 및 변환하여 마크다운 텍스트로 치환합니다."""
    # ... 코드 생략
```

### 2.2. 로컬 Dockerfile
용량이 6GB에 육박하는 Unstructured 베이스 이미지 위에, MCP를 설치하고 래핑 스크립트를 올립니다.
```dockerfile
FROM quay.io/unstructured-io/unstructured:latest
USER root
RUN pip install "mcp[cli]" pydantic
COPY mcp_unstructured_server.py /app/mcp_unstructured_server.py
ENTRYPOINT ["python3", "/app/mcp_unstructured_server.py"]
```

## 3. 설정 (mcp_config.json)
Antigravity 에이전트 내부에 이 서버를 다음과 같이 영구 등록하였습니다:
```json
"unstructured": {
    "command": "wsl",
    "args": [
        "-u", "root", "docker", "run", "-i", "--rm",
        "-v", "/mnt/c:/mnt/c", "-v", "/mnt/d:/mnt/d", 
        "antigravity-unstructured-mcp"
    ]
}
```
> **참고:** C드라이브와 D드라이브 전체를 도커 내부에 마운트(`/mnt/c:/mnt/c`)하여, 사용자가 어느 경로의 문서를 입력하더라도 도커 공간과 Host OS의 경로가 일치해 완벽히 읽을 수 있도록 세팅된 것이 핵심입니다.

## 4. 디버깅 및 활용
적용이 완료되면, 에이전트(저장소) 측에서 `read_unstructured_document`와 같은 형태로 호출할 수 있게 됩니다.
혹여나 도커 데몬이 오작동할 경우, `wsl docker ps` 혹은 `wsl docker images` 명령어를 통해 이미지가 정상 빌드되어 있는지 확인 부탁드립니다.
