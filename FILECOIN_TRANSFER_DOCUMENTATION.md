# 파일코인(Filecoin) 전송 기능 개발 문서

## 📋 문서 개요

**프로젝트명**: 파일코인 전송 기능  
**문서 버전**: 1.0  
**작성일**: 2026-01-05  
**대상**: 개발팀

---

## 🎯 프로젝트 요약

### 목적
Filecoin 블록체인을 통해 파일코인(FIL)을 전송하는 데스크톱 애플리케이션 기능 개발

### 핵심 기능
- 지갑 생성 및 관리
- 엑셀 파일을 통한 배치 전송 데이터 관리
- 선택한 항목에 대한 파일코인 전송
- 전송 상태 추적 및 확인
- 전송 내역 엑셀 다운로드

### 기술 스택
| 구분 | 기술 |
|------|------|
| 프론트엔드 | PyQt5, Qt Designer |
| 백엔드 | Python, requests |
| 데이터 처리 | pandas, pickle |
| 블록체인 통신 | Filecoin RPC API (JSON-RPC 2.0) |

---

## 🏗️ 아키텍처 개요

### 시스템 구조
```
┌─────────────────────────────────────────┐
│         프론트엔드 (PyQt5 UI)            │
│  - file_main.py (File_dialog 클래스)     │
└──────────────┬──────────────────────────┘
               │ 직접 호출
               ↓
┌─────────────────────────────────────────┐
│         백엔드 (Python)                  │
│  - wallet/file_wallet.py                 │
│    • File_Handler 클래스                 │
│    • FileApi 클래스                      │
└──────────────┬──────────────────────────┘
               │ HTTP POST (JSON-RPC 2.0)
               ↓
┌─────────────────────────────────────────┐
│      Filecoin RPC 노드                  │
│  http://3.37.85.170:12000/rpc/v0        │
└─────────────────────────────────────────┘
```

### 주요 특징
- **단일 프로세스**: 프론트엔드와 백엔드가 같은 Python 프로세스에서 실행
- **동기 처리**: RPC 호출 완료까지 UI 대기
- **직접 호출**: 별도 서버 없이 클래스 직접 인스턴스화
- **로컬 저장**: pickle 파일로 데이터 영구 저장

---

## 📁 파일 구조

### 핵심 파일
```
erso/
├── file_main.py              # 프론트엔드 UI 로직
├── wallet/
│   └── file_wallet.py        # 백엔드 블록체인 통신
├── bot_ui/
│   └── mainWindow.ui         # Qt Designer UI 파일
└── utility/
    ├── filData.pkl           # 전송 데이터 저장
    └── fil_delete            # 지갑 정보 저장
```

---

## 🔧 개발 전 필수 준비사항

### ⚠️ 중요: Filecoin 노드 셋업 필수

이 애플리케이션은 **Filecoin RPC 노드가 반드시 필요**합니다.

#### 필요한 노드 설정
- **RPC 엔드포인트**: `http://3.37.85.170:12000/rpc/v0` (현재 비활성화)
- **인증**: Bearer Token (JWT)
- **프로토콜**: JSON-RPC 2.0

#### 필수 RPC 메서드
노드에서 다음 메서드들이 지원되어야 합니다:

1. `Filecoin.WalletNew` - 지갑 생성
2. `Filecoin.WalletBalance` - 잔고 조회
3. `Filecoin.WalletValidateAddress` - 주소 검증
4. `Filecoin.MpoolPushMessage` - 트랜잭션 전송
5. `Filecoin.StateWaitMsg` - 트랜잭션 상태 확인

#### 설정 위치
`wallet/file_wallet.py` 파일에서 다음 값들을 설정:
- `self.url`: RPC 엔드포인트 URL
- `self.token`: JWT 인증 토큰

---

## 🎨 UI 구성

### 화면 레이아웃
![파일코인 전송 UI](./images/filecoin_ui.png)

### 주요 UI 영역

#### 1. 지갑 관리 영역
- 지갑 주소 입력 필드
- 지갑 생성 버튼
- 주소 적용 버튼
- 잔고 표시 레이블

#### 2. 데이터 관리 영역
- 엑셀 파일 업로드 버튼
- 전체 선택/해제 버튼
- 엑셀 다운로드 버튼

#### 3. 전송 데이터 테이블
| 컬럼 | 설명 |
|------|------|
| 체크박스 | 항목 선택 |
| Index | 순번 |
| 신청 ID | 고유 식별자 |
| 지갑주소 | 수신 주소 |
| 최종출금액 | 전송 금액 |
| 업로드 일시 | 등록 시간 |
| 상태 | 준비/전송 중.../전송완료/전송실패 |
| TXID | 트랜잭션 ID |

#### 4. 전송 제어 영역
- 선택 송금 버튼
- 송금 확인 버튼

---

## 💻 백엔드 클래스 상세

### File_Handler 클래스
**위치**: `wallet/file_wallet.py`  
**역할**: Filecoin 전송 및 조회 핵심 로직

#### 초기화
```python
File_Handler(address="지갑주소")
```

#### 주요 메서드

| 메서드 | 기능 | 반환값 |
|--------|------|--------|
| `is_valid(address)` | 주소 유효성 검증 | bool |
| `account_balance(address)` | 잔고 조회 (FIL 단위) | float |
| `send_fil(wallet, amount)` | 파일코인 전송 | str (TXID) 또는 False |
| `get_txid_info(txid)` | 트랜잭션 상태 확인 | bool |

#### 중요 사항
- 금액 변환: FIL ↔ attoFIL (1 FIL = 10^18 attoFIL)
- Decimal 사용으로 정밀한 계산 보장
- 모든 메서드는 예외 처리 포함

### FileApi 클래스
**위치**: `wallet/file_wallet.py`  
**역할**: 지갑 생성

#### 주요 메서드
- `create_account()`: 새 지갑 주소 생성 (secp256k1 타입)

---

## 🔄 주요 기능 플로우

### 1. 지갑 생성 플로우
```
사용자 클릭 → 확인 다이얼로그 → FileApi.create_account() 
→ Filecoin.WalletNew RPC 호출 → 주소 반환 → UI 표시
```

### 2. 주소 적용 및 잔고 조회 플로우
```
주소 입력 → 주소 적용 버튼 → File_Handler 생성 
→ account_balance() 호출 → Filecoin.WalletBalance RPC 호출 
→ 잔고 반환 (attoFIL → FIL 변환) → UI 표시
```

### 3. 엑셀 업로드 플로우
```
업로드 버튼 → 파일 선택 → pandas로 읽기 
→ 상태/업로드일시/TXID 컬럼 추가 → filData.pkl 저장 
→ 테이블에 표시
```

### 4. 파일코인 전송 플로우
```
항목 선택 → 송금 버튼 → 확인 다이얼로그 
→ 조건 확인 (체크박스 + 상태) 
→ send_fil() 호출 → Filecoin.MpoolPushMessage RPC 호출 
→ TXID 반환 → 상태 "전송 중..." 업데이트 → 파일 저장
```

### 5. 전송 확인 플로우
```
항목 선택 → 확인 버튼 → 확인 다이얼로그 
→ TXID 추출 → get_txid_info() 호출 
→ Filecoin.StateWaitMsg RPC 호출 
→ ExitCode 확인 (0=성공) → 상태 업데이트 → 파일 저장
```

---

## 📊 데이터 저장 구조

### 저장 위치
- 전송 데이터: `./utility/filData.pkl`
- 지갑 정보: `./utility/fil_delete`

### 데이터 형식
- **형식**: Pickle (Python 객체 직렬화)
- **구조**: pandas DataFrame
- **자동 추가 컬럼**: 상태, 업로드 일시, TXID

### 상태 값
- `준비`: 전송 대기
- `전송 중...`: 블록체인에 제출됨
- `전송실패`: 전송 실패 (재시도 가능)
- `전송완료`: 블록체인에서 확인 완료

---

## ⚙️ RPC 통신 상세

### 요청 형식
```json
{
  "jsonrpc": "2.0",
  "method": "Filecoin.{MethodName}",
  "params": [...],
  "id": 1
}
```

### 인증 헤더
```
Content-Type: application/json
Authorization: Bearer {JWT_TOKEN}
```

### 응답 처리
- 성공: `result` 필드에 데이터
- 실패: `error` 필드에 에러 정보

---



### 주요 에러 케이스
1. **네트워크 에러**: RPC 노드 연결 실패
2. **인증 에러**: JWT 토큰 만료/무효
3. **잔고 부족**: 전송 금액 > 잔고
4. **주소 오류**: 잘못된 지갑 주소
5. **트랜잭션 실패**: ExitCode != 0

---

## 📝 개발 시 참고사항

### 금액 단위 변환
- **API 통신**: attoFIL 단위 (문자열)
- **UI 표시**: FIL 단위 (float)
- **변환 공식**: `FIL = attoFIL / 10^18`
- **사용 라이브러리**: Decimal (정밀도 보장)

### 상태 관리
- 상태 변경 시 반드시 pickle 파일 저장
- UI 테이블과 파일 데이터 동기화 유지
- 상태 전이: 준비 → 전송 중... → 전송완료/전송실패

### 성능 고려사항
- 전송 간 3초 대기 (time.sleep)
- 확인 간 1초 대기 (time.sleep)
- 대량 데이터 처리 시 배치 크기 고려

---

## 🔗 관련 파일 참조

### 프론트엔드
- `ui_image.png`: UI


### 백엔드
- `wallet/file_wallet.py`: Filecoin RPC 통신 로직

---
