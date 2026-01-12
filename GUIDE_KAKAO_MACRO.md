# 카카오톡 PC 강화 매크로 상세 가이드 (WSL 환경)

이 문서는 WSL 환경에서 카카오톡 PC 채팅창에 `/강화` 명령을 자동 입력하고, 봇 응답을 확인해 +17강이 나올 때까지 반복하는 파이썬 매크로를 실행하는 방법을 단계별로 정리합니다.

## 준비물
- Windows에 설치된 카카오톡 PC
- Windows에 설치된 Python 3
- WSL (Ubuntu 등)
- 이 저장소의 `kakao_enhance_macro.py`, `requirements.txt`

## 1. Windows Python 설치 확인
WSL 터미널에서 Windows Python이 보이는지 확인합니다.

```bash
python.exe --version
```

`python.exe`가 없으면 Windows에 Python 3을 설치한 뒤 다시 확인하세요.

## 2. Windows 사용자명 확인
WSL에서 Windows 사용자명을 확인합니다.

```bash
cmd.exe /c "echo %USERNAME%"
```

출력된 값을 `<WIN_USER>`로 사용합니다.

## 3. Windows 쪽 작업 폴더 생성 및 파일 복사
WSL에서 Windows 파일 시스템 경로로 이동합니다.

```bash
mkdir -p /mnt/c/Users/<WIN_USER>/kakao-macro
cp /home/ksw6895/Projects/upsword/kakao_enhance_macro.py /mnt/c/Users/<WIN_USER>/kakao-macro/
cp /home/ksw6895/Projects/upsword/requirements.txt /mnt/c/Users/<WIN_USER>/kakao-macro/
cd /mnt/c/Users/<WIN_USER>/kakao-macro
```

## 4. Windows 가상환경 생성 (중요)
카카오톡은 Windows 앱이므로, Windows Python 가상환경을 사용해야 합니다.

```bash
python.exe -m venv .venv
```

위 명령이 실패하면 아래를 시도하세요.

```bash
powershell.exe -Command "py -3 -m venv .venv"
```

## 5. 필수 라이브러리 설치

```bash
./.venv/Scripts/python.exe -m pip install --upgrade pip
./.venv/Scripts/python.exe -m pip install -r requirements.txt
```

## 6. 카카오톡 PC 준비
1) 카카오톡 PC에서 강화할 채팅방을 엽니다.  
2) 채팅 내용 영역에서 **최근 몇 개 메시지만 드래그**해 `Ctrl+C`가 동작하는지 확인합니다.  
   - 대화가 많으면 `Ctrl+A`는 카카오톡이 멈출 수 있으니 피하세요.  
3) 입력기가 **한글(IME)** 로 설정되어 있는지 확인합니다.  
4) 자동화 중에는 채팅방 창이 포그라운드에 있어야 합니다.

## 7. 매크로 실행

```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py
```

실행하면 다음 순서로 진행됩니다.
1) 터미널에서 **몇 강에서 멈출지** 숫자를 입력합니다. (빈 값이면 기본값 17)  
1) "Move mouse over the chat history area..."가 뜨면 **대화 내용 영역**에 마우스를 올려둔 뒤 Enter  
2) "Move mouse over the input box..."가 뜨면 **입력창**에 마우스를 올려둔 뒤 Enter  
3) 3초 대기 후 강화 명령 자동 실행

`--copy-mode drag`를 사용할 경우, 대화 영역 위치 외에 **드래그 시작/끝 위치**를 추가로 묻습니다.

매크로는 `/강화` → `Tab` → `Enter` 순으로 입력합니다.
기본값은 **타이핑(type) 방식**이라서, `/강화`가 명령어로 인식됩니다.
기본 복사 방식은 **drag 모드**입니다.

## 8. 동작 방식 요약
- 채팅창 **최근 영역(기본 tail 모드)** 또는 전체 복사(full 모드)로 텍스트를 읽습니다.
- 아래 3가지 결과를 감지합니다.
  - 강화 성공
  - 강화 유지
  - 강화 파괴
- 강화 성공에서 `+숫자 → +숫자`가 보이면 레벨을 확인합니다.
- 목표(+17) 달성 시 자동 종료합니다.

## 9. 옵션 사용 방법
### 9-1. 창 제목으로 자동 활성화
카카오톡 창 제목 일부를 알고 있다면 사용 가능합니다.

```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --title "채팅방 제목"
```

### 9-2. 보정 단계 생략
이미 클릭 위치가 필요 없고 포커스만 맞으면 된다면 사용합니다.

```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --no-calibrate
```

### 9-3. 응답 대기 시간 늘리기

```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --timeout 30
```

### 9-4. 목표 강도 직접 지정
실행 시 입력 대신 숫자를 고정하려면 사용합니다.

```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --target 17
```

실행 때마다 입력하고 싶다면:
```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --prompt-target
```

### 9-5. 대화 복사 방식 변경
대화가 많아 `Ctrl+A`가 멈추면 복사 방식을 바꾸세요.

**tail 모드**: 마지막 부분만 선택해서 복사  
```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --copy-mode tail
```

페이지 수를 늘리고 싶다면:
```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --copy-mode tail --tail-pages 5
```

**full 모드**: 전체 복사 (대화가 많으면 멈출 수 있음)  
```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --copy-mode full
```

**drag 모드(기본값)**: 지정한 영역을 드래그로 선택해서 복사  
```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --copy-mode drag
```

### 9-6. /강화 입력 방식 변경
기본은 **type 모드**입니다. 그래도 명령어 인식이 안 되면 `paste`로 바꿔보세요.

```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --input-mode paste
```

타이핑 속도를 늦추고 싶다면:
```bash
./.venv/Scripts/python.exe kakao_enhance_macro.py --input-mode type --type-interval 0.05
```

## 10. 중지 방법
- WSL 터미널에서 `Ctrl+C`
- 또는 마우스를 화면 **왼쪽 상단 모서리**로 옮기면 즉시 중지됩니다 (PyAutoGUI failsafe)

## 11. 자주 발생하는 문제와 해결
### Q1. "Timeout waiting for response"가 반복됨
- 채팅 복사가 제대로 안 되는 경우입니다.
- 대화가 많은 방이면 `--copy-mode tail` 또는 `--copy-mode drag`를 사용하세요.
- 필요하면 다시 실행하여 위치 보정을 하세요.

### Q2. `Ctrl+A`를 하자마자 카카오톡이 멈춤
- 대화가 너무 길면 전체 복사에서 멈출 수 있습니다.
- `--copy-mode tail`을 사용하거나, 채팅방을 새로 만들어 대화량을 줄이세요.

### Q3. 한글 입력이 깨지거나 명령이 이상하게 입력됨
- 직접 타이핑 대신 클립보드 붙여넣기를 사용하므로 보통 해결됩니다.
- 그래도 문제가 있으면 다른 프로그램이 클립보드를 점유하는지 확인하세요.

### Q4. /강화가 일반 텍스트로 전송됨
- 입력기가 **한글**로 되어 있는지 확인하세요.
- `--input-mode type`이 기본입니다. 그래도 안 되면 `--input-mode paste`로 시도하세요.

### Q5. 채팅방 창이 갑자기 닫힘
- 최신 버전은 `Esc` 키를 보내지 않습니다. Windows 폴더에 최신 파일로 덮어쓰세요.
- 드래그 시작/끝 좌표가 **대화 영역 안쪽**인지 다시 보정하세요.

### Q6. 카카오톡 창이 다른 창에 가려짐
- 매크로는 화면에 떠 있는 창에만 동작합니다.
- 실행 중에는 카카오톡 창을 가장 앞으로 유지하세요.

## 12. 참고
- 이 매크로는 화면 자동화를 사용합니다. 실행 중에는 마우스/키보드 조작이 자동화와 충돌할 수 있습니다.
- 사용 환경(해상도, DPI, 창 위치)에 따라 동작이 달라질 수 있습니다.
