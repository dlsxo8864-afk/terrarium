# 📖 패턴 스토리 Instagram 자동화

인테리어 패턴의 숨겨진 역사적 스토리를 발굴하여 Instagram 콘텐츠로 자동 생성 및 업로드하는 프로젝트

## 🎯 프로젝트 목표

- **차별화된 콘텐츠**: 단순 패턴 소개가 아닌 역사적 스토리로 감성 자극
- **자동화**: AI 기반 콘텐츠 생성 및 Instagram 자동 업로드
- **성장 전략**: 공유 욕구를 극대화하여 팔로워 확보

## ✨ 주요 기능

- 📚 5개 패턴의 역사적 스토리 데이터베이스
- 🎨 Instagram 캐러셀 슬라이드 자동 생성 (5장)
- ✍️ AI 기반 스토리텔링 (OpenAI GPT)
- 📱 Instagram 자동 포스팅
- 🎭 감성적인 비주얼 디자인

## 📂 프로젝트 구조

```
pattern-story-automation/
├── main.py                          # 메인 실행 스크립트
├── requirements.txt                 # Python 패키지 목록
├── .env.example                     # 환경변수 예시
│
├── data/
│   └── patterns_database.json       # 패턴 데이터베이스
│
├── src/
│   ├── image_generator.py           # 슬라이드 이미지 생성
│   ├── story_generator.py           # AI 스토리 생성
│   └── instagram_poster.py          # Instagram 업로드
│
├── assets/
│   ├── templates/                   # Figma 템플릿 (옵션)
│   ├── fonts/                       # 폰트 파일
│   └── generated/                   # AI 생성 이미지
│
├── output/                          # 생성된 슬라이드 저장
│
└── config/                          # 설정 파일 & 세션
```

## 🚀 빠른 시작

### 1. 환경 설정

```bash
# 프로젝트 디렉토리로 이동
cd pattern-story-automation

# Python 가상환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt
```

### 2. 환경변수 설정

`.env` 파일을 생성하고 다음 내용을 입력:

```bash
# OpenAI API (스토리 생성용)
OPENAI_API_KEY=your_openai_api_key_here

# Instagram 계정
INSTAGRAM_USERNAME=your_instagram_username
INSTAGRAM_PASSWORD=your_instagram_password
```

### 3. 테스트 실행

```bash
# 이미지 생성 테스트 (업로드 없음)
python main.py --test

# 특정 패턴으로 테스트
python main.py --test --pattern 1
```

### 4. 실제 포스팅

```bash
# 다음 패턴 자동 포스팅
python main.py --post

# 특정 패턴 포스팅
python main.py --post --pattern 2
```

## 📊 패턴 데이터베이스

현재 포함된 패턴:

1. **HERRINGBONE (헤링본)** - 로마 군인들이 걸었던 그 길
2. **DAMASK (다마스크)** - 실크로드의 마지막 선물
3. **TERRAZZO (테라조)** - 베네치아 노동자들의 반란
4. **TARTAN (타탄 체크)** - 전쟁터에서 런웨이까지
5. **ARABESQUE (아라베스크)** - 신을 그리지 않는 자들의 기도

### 새로운 패턴 추가

`data/patterns_database.json`에 다음 형식으로 추가:

```json
{
  "id": 6,
  "name": "PATTERN_NAME",
  "korean_name": "패턴명",
  "headline": "헤드카피",
  "origin": "기원지",
  "period": "시대",
  "keywords": ["키워드1", "키워드2"],
  "story": {
    "intro": "도입 문단",
    "development": "전개 문단",
    "impact": "영향 문단",
    "conclusion": "결론 문단"
  },
  "visual_prompt": "AI 이미지 생성 프롬프트",
  "hashtags": ["해시태그1", "해시태그2"],
  "posted": false,
  "scheduled_date": "2026-01-25"
}
```

## 🎨 콘텐츠 구조

### 슬라이드 1: 표지
- 패턴 비주얼 배경
- 패턴 이름 (영문 대문자)
- 헤드카피

### 슬라이드 2-4: 스토리텔링
- 미니멀한 배경
- 역사적 스토리 (3-4개 문단)
- 감성적인 타이포그래피

### 슬라이드 5: 적용 사례
- 현대 활용 사례 설명
- CTA (저장, 공유 유도)

## 🔧 커스터마이징

### 폰트 변경

`src/image_generator.py`의 `_load_fonts()` 메서드 수정:

```python
self.fonts = {
    "title": ImageFont.truetype("path/to/your/font.ttf", 100),
    "body": ImageFont.truetype("path/to/your/font.ttf", 36)
}
```

### 컬러 변경

`src/image_generator.py`의 `colors` dict 수정:

```python
self.colors = {
    "primary": (40, 40, 40),       # 텍스트 색상
    "secondary": (250, 248, 240),  # 배경 색상
    "accent": (180, 150, 120)      # 강조 색상
}
```

### AI 모델 변경

`src/story_generator.py`에서 모델 변경:

```python
response = self.client.chat.completions.create(
    model="gpt-4",  # gpt-3.5-turbo, gpt-4-turbo 등
    ...
)
```

## 📅 자동화 스케줄링

### cron 사용 (Linux/Mac)

```bash
# crontab 편집
crontab -e

# 매일 오전 10시 자동 포스팅
0 10 * * * cd /path/to/pattern-story-automation && /path/to/venv/bin/python main.py --post

# 매주 월/수/금 오후 6시 포스팅
0 18 * * 1,3,5 cd /path/to/pattern-story-automation && /path/to/venv/bin/python main.py --post
```

### Windows 작업 스케줄러

1. 작업 스케줄러 열기
2. "기본 작업 만들기" 클릭
3. 트리거: 원하는 시간 설정
4. 작업: `python.exe` 경로 지정
5. 인수: `C:\path\to\pattern-story-automation\main.py --post`

## 🔐 보안 주의사항

- `.env` 파일은 **절대 Git에 커밋하지 마세요**
- Instagram 계정은 **2단계 인증 해제** 필요 (또는 앱 비밀번호 사용)
- API 키는 **읽기 전용 권한**으로 제한 권장
- 세션 파일(`config/`)은 `.gitignore`에 추가

## 📈 성장 전략

### 해시태그 전략
```
핵심: #인테리어패턴 #디자인역사 #패턴스토리
니치: #빈티지인테리어 #역사속디자인
트렌드: #오늘의디자인 #감성인테리어
```

### 포스팅 최적 시간
- 평일: 오전 10시, 오후 6시
- 주말: 오전 11시, 오후 3시

### 인게이지먼트 증대
- 스토리에 질문 삽입
- 팔로워 투표 기능
- 시리즈화 (요일별 테마)

## 🐛 트러블슈팅

### Instagram 로그인 실패
```
해결: 2단계 인증 끄기 또는 앱 비밀번호 사용
```

### 폰트 로드 실패
```
해결: assets/fonts/ 디렉토리에 .ttf 파일 추가
또는 기본 폰트 사용 (자동 fallback)
```

### OpenAI API 오류
```
해결: API 키 확인 및 크레딧 잔액 확인
AI 없이도 기본 스토리로 작동 가능
```

## 📚 참고 자료

- [Pillow 문서](https://pillow.readthedocs.io/)
- [OpenAI API 문서](https://platform.openai.com/docs)
- [instagrapi 문서](https://github.com/adw0rd/instagrapi)

## 🎯 로드맵

- [ ] Stable Diffusion 통합 (패턴 이미지 자동 생성)
- [ ] 웹 대시보드 (Flask/Streamlit)
- [ ] 분석 기능 (인기 패턴, 최적 시간)
- [ ] 다국어 지원 (영어, 일본어)
- [ ] TikTok, Pinterest 연동

## 📄 라이선스

MIT License

## 🙋 문의

프로젝트 관련 문의나 제안은 Issues 탭에서 남겨주세요!

---

**Made with ❤️ for pattern lovers**
