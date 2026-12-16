# 제조 품질 현황 대시보드

AI 비전검사 PoC 준비를 위한 품질 데이터 모니터링. CSV 또는 자동 생성된 60건의 샘플 데이터를 사용합니다. AI 모델, DB, 로그인, 외부 API는 사용하지 않습니다.

## 파일 구성
- `app.py`: 전체 앱
- `requirements.txt`: 의존성
- `README.md`: 실행 및 배포 안내

## Windows 11 / VS Code 실행
Python 3.12 권장(3.13도 의존성 지원 환경에서 사용 가능). VS Code에서 프로젝트 폴더를 열고 터미널(PowerShell)을 실행합니다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
3.13을 설치했다면 첫 줄의 `-3.12`를 `-3.13`으로 변경합니다. 위 명령은 가상환경 활성화 없이 실행하므로 PowerShell 실행 정책 변경이 필요 없습니다. VS Code에서 Python: Select Interpreter로 `.venv`를 선택합니다. 브라우저에서 http://localhost:8501 접속. 종료는 Ctrl+C.

## CSV 형식
```csv
inspection_date,product_id,result,defect_type,confidence
2026-10-01,P001,OK,None,0.98
2026-10-01,P002,NG,Scratch,0.91
2026-10-02,P003,OK,None,0.96
2026-10-02,P004,NG,Crack,0.88
```
UTF-8(BOM 포함 가능) 또는 CP949. 날짜는 YYYY-MM-DD 권장, 결과는 OK/NG, confidence는 0~1. 한 행은 검사 한 건입니다. 샘플의 product_id는 반복 검사되는 제품 식별자입니다. NG의 결함 유형이 없으면 Unknown으로 표시합니다. 날짜만 같은 행은 원본 순서를 유지합니다. 정확한 최신 순서가 필요하면 검사 시각을 포함하세요.

## GitHub 업로드 (웹 UI)
1. https://github.com/new 에서 `manufacturing-quality-dashboard` 저장소를 생성합니다. 교육용 공개 저장소를 권장합니다.
2. 빈 저장소의 uploading an existing file 링크 또는 Add file → Upload files를 선택합니다.
3. app.py, requirements.txt, README.md 세 파일을 올리고 Commit changes를 누릅니다.
4. 기본 브랜치(main) 루트에 세 파일이 있는지 확인합니다. `.venv`, 실제 기업 검사 데이터, 비밀정보는 올리지 않습니다.

## Streamlit Community Cloud 배포
1. https://share.streamlit.io/ 접속 후 로그인하고 GitHub 계정을 연결합니다.
2. Create app에서 기존 GitHub 저장소로 배포하는 옵션을 선택합니다.
3. Repository: 생성한 저장소, Branch: main, Main file path: app.py 입력.
4. Python 버전 선택이 제공되면 로컬과 같은 지원 버전(예: 3.12)을 선택합니다.
5. Deploy를 누르고 설치/실행 로그를 확인합니다. 생성된 앱 URL로 접속합니다.
6. 이후 GitHub의 소스 변경을 커밋하면 일반적으로 앱에 반영됩니다. 오류 시 앱 관리 화면의 로그를 확인하세요.

## 검증 체크리스트
- CSV 없이 60건 표시, 샘플 CSV 다운로드 가능
- 위 4건 CSV 업로드 시 전체 4, OK 2, NG 2, 불량률 50%
- NG 필터 적용 시 불량률 100% (필터 결과의 비율)
- 빈 필터 결과는 0건, 불량률은 대시(계산 불가)
- 잘못된 컬럼, 날짜, 결과, confidence는 오류 안내
- OK만 있는 경우 불량 그래프 대신 안내
- 날짜별 차트는 데이터가 있는 날짜만 표시(미수집 날짜를 0으로 가정하지 않음)

## 비전검사 PoC 확장
카메라/이미지 입력, 모델 추론, 실제 검사 결과 저장, 판정 기준 및 검증 지표, 실시간 장비 연동을 추가할 수 있습니다.
