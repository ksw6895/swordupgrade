# 카카오톡 PC 강화 매크로 (Windows 전용)

이 저장소는 카카오톡 PC 채팅방에서 `/강화` 명령을 자동으로 입력하고 결과를 읽어 목표 강화까지 반복하는 파이썬 매크로입니다.
Windows에서만 동작합니다. (카카오톡 PC가 Windows 앱이기 때문)

## 동작 방식 요약 (업데이트 반영)
- 일반 모드: `/강화` 전송 → 결과(강화 성공/유지/파괴) 인식 → 다음 `/강화`
- 빠른 모드(기본): 현재 레벨을 아직 못 읽었거나 `목표 레벨 - 4` 이하로 뒤처져 있으면 0.5초 간격으로 `/강화`를 계속 보냅니다
- 목표 레벨 도달 시 자동 종료

## 공통 준비물
- Windows PC
- 카카오톡 PC
- Python 3 (설치 안 되어 있어도 아래에서 안내)

## Git 미설치 사용자용 가이드 (ZIP 다운로드)

### 1) GitHub에서 파일 받기
1. 이 페이지 오른쪽 위 **초록색 `Code` 버튼** 클릭
2. **Download ZIP** 클릭
3. 받은 zip 파일을 아래 폴더에 **압축 해제**

```
C:\Users\<내계정>\kakao-macro
```

예: `C:\Users\홍길동\kakao-macro`

### 2) Python 설치 확인
1. Windows에서 **PowerShell** 열기 (시작 메뉴에서 `PowerShell` 검색)
2. 아래 입력 후 Enter

```
py -3 --version
```

- 버전이 나오면 OK
- `py`가 없다고 나오면 아래를 시도:

```
python --version
```

둘 다 안되면 Python을 설치하세요.
- https://www.python.org/downloads/ 에서 Windows용 다운로드
- 설치 중 `Add python.exe to PATH` 체크

### 3) 가상환경 만들기
PowerShell에서 아래 실행:

```
cd $env:USERPROFILE\kakao-macro
py -3 -m venv .venv
```

`py`가 없다면:

```
python -m venv .venv
```

### 4) 필요한 라이브러리 설치

```
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt
```

### 5) 카카오톡 준비
1. 카카오톡 PC에서 강화할 **채팅방 열기**
2. 채팅 내용 영역에서 **최근 몇 개 메시지만 드래그**해 `Ctrl+C`가 되는지 확인
3. 입력기가 **한글(IME)** 인지 확인
4. 실행 중에는 카카오톡 창을 **항상 맨 앞**에 두기

### 6) 매크로 실행

```
.\.venv\Scripts\python kakao_enhance_macro.py
```

실행 순서:
1. 목표 강화 수치를 입력 (빈 값이면 17)
2. "Move mouse over the chat history area..." 뜨면 **채팅 내용 영역**에 마우스를 올려두고 Enter
3. "Move mouse over the input box..." 뜨면 **입력창**에 마우스를 올려두고 Enter
4. 3초 후 자동 실행

### 7) 중지 방법
- PowerShell에서 `Ctrl+C`
- 또는 마우스를 화면 **왼쪽 상단 모서리**로 이동 (PyAutoGUI failsafe)

### 8) 업데이트 방법 (ZIP 방식)
1. 위와 같은 방법으로 ZIP을 다시 다운로드
2. 기존 폴더에 덮어쓰기 (또는 새 폴더에 풀기)
3. 필요하면 `라이브러리 설치` 단계만 다시 실행

## Git 설치 사용자용 가이드 (git clone)

### 1) Git 설치 확인
PowerShell에서 아래 입력:

```
git --version
```

- 버전이 나오면 OK
- 없다면 설치하세요: https://git-scm.com/download/win
  - 설치는 기본값으로 `Next`만 눌러도 됩니다

### 2) 저장소 내려받기 (clone)
PowerShell에서 아래 실행:

```
cd $env:USERPROFILE
git clone https://github.com/ksw6895/swordupgrade kakao-macro
```

### 3) Python 설치 확인
Git을 설치해도 Python은 별도입니다. 아래로 확인:

```
py -3 --version
```

`py`가 없으면:

```
python --version
```

둘 다 안되면 Python 설치:
- https://www.python.org/downloads/
- 설치 중 `Add python.exe to PATH` 체크

### 4) 가상환경 만들기

```
cd $env:USERPROFILE\kakao-macro
py -3 -m venv .venv
```

`py`가 없다면:

```
python -m venv .venv
```

### 5) 필요한 라이브러리 설치

```
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt
```

### 6) 카카오톡 준비
1. 카카오톡 PC에서 강화할 **채팅방 열기**
2. 채팅 내용 영역에서 **최근 몇 개 메시지만 드래그**해 `Ctrl+C`가 되는지 확인
3. 입력기가 **한글(IME)** 인지 확인
4. 실행 중에는 카카오톡 창을 **항상 맨 앞**에 두기

### 7) 매크로 실행

```
.\.venv\Scripts\python kakao_enhance_macro.py
```

### 8) 업데이트 방법 (Git 방식)
1. PowerShell에서 저장소 폴더로 이동

```
cd $env:USERPROFILE\kakao-macro
```

2. 최신 코드 내려받기

```
git pull
```

3. 필요하면 라이브러리 다시 설치

```
.\.venv\Scripts\python -m pip install -r requirements.txt
```

## 옵션/문제 해결
자세한 옵션과 문제 해결은 아래 문서를 그대로 따라주세요.
- `GUIDE_KAKAO_MACRO_WINDOWS.md` (Windows에서 바로 실행용)
- `GUIDE_KAKAO_MACRO.md` (WSL 사용자는 이 문서)

## 주의사항
- 화면 자동화 방식이라 실행 중 키보드/마우스 조작이 섞이면 오동작할 수 있습니다.
- 해상도/DPI/창 위치에 따라 인식이 달라질 수 있습니다.
