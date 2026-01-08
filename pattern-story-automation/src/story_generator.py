"""
AI 기반 패턴 스토리 생성 모듈
OpenAI GPT를 사용하여 감성적인 역사 스토리 생성
"""

import os
from openai import OpenAI


class PatternStoryGenerator:
    """패턴 역사 스토리 생성기"""

    def __init__(self, api_key=None):
        """
        Args:
            api_key: OpenAI API 키 (없으면 환경변수에서 로드)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            print("⚠️  OpenAI API 키가 설정되지 않았습니다.")
            print("   환경변수 OPENAI_API_KEY를 설정하거나 .env 파일에 추가하세요.")
            self.client = None
        else:
            self.client = OpenAI(api_key=self.api_key)

    def generate_story(self, pattern_info, temperature=0.8):
        """
        패턴 정보를 바탕으로 감성적인 스토리 생성

        Args:
            pattern_info: 패턴 정보 dict (name, origin, period, keywords 포함)
            temperature: 창의성 수준 (0.0-1.0, 높을수록 창의적)

        Returns:
            dict: {intro, development, impact, conclusion} 형태의 스토리
        """
        if not self.client:
            # API 키가 없으면 기본 스토리 반환
            return self._get_default_story(pattern_info)

        prompt = self._create_prompt(pattern_info)

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "당신은 인테리어 패턴의 역사를 감성적으로 풀어내는 스토리텔러입니다. "
                                   "비앙코 카라라 대리석처럼 구체적인 역사와 인물, 사건을 중심으로 "
                                   "독자의 감성을 자극하는 짧고 강렬한 이야기를 만듭니다."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=temperature,
                max_tokens=1000
            )

            story_text = response.choices[0].message.content
            return self._parse_story(story_text)

        except Exception as e:
            print(f"⚠️  스토리 생성 중 오류 발생: {e}")
            return self._get_default_story(pattern_info)

    def _create_prompt(self, pattern_info):
        """GPT 프롬프트 생성"""
        prompt = f"""
패턴 정보:
- 이름: {pattern_info.get('korean_name', pattern_info['name'])}
- 기원: {pattern_info['origin']}
- 시대: {pattern_info['period']}
- 키워드: {', '.join(pattern_info['keywords'])}

다음 규칙을 따라 스토리를 작성하세요:

1. **4개 문단 구조** (각 문단은 2-3문장):
   - [도입] 시대와 장소, 상황 제시
   - [전개] 패턴 탄생의 구체적 사건/인물
   - [영향] 역사적 의미와 파급효과
   - [결론] 현재와 연결되는 통찰

2. **스타일**:
   - 구체적인 인물명, 장소명, 연도 포함
   - 시적이고 감성적인 문체
   - "~습니다", "~했죠", "~된 것이 아닐까요" 등 부드러운 어미
   - 각 문단을 구분하기 위해 문단 사이에 빈 줄 추가

3. **예시 톤**:
   "비앙코 카라라를 아시나요? 미켈란젤로가 석상을 제작하기 위해 배로 옮겼던..."

각 문단을 명확히 구분하여 작성해주세요:

[도입]
(첫 번째 문단)

[전개]
(두 번째 문단)

[영향]
(세 번째 문단)

[결론]
(네 번째 문단)
"""
        return prompt

    def _parse_story(self, story_text):
        """생성된 스토리를 구조화된 dict로 파싱"""
        sections = {
            "intro": "",
            "development": "",
            "impact": "",
            "conclusion": ""
        }

        # 섹션별로 분리
        lines = story_text.strip().split('\n')
        current_section = None

        section_keywords = {
            "[도입]": "intro",
            "[전개]": "development",
            "[영향]": "impact",
            "[결론]": "conclusion"
        }

        current_text = []

        for line in lines:
            line = line.strip()

            # 섹션 헤더 확인
            matched_section = None
            for keyword, section_name in section_keywords.items():
                if keyword in line:
                    matched_section = section_name
                    break

            if matched_section:
                # 이전 섹션 저장
                if current_section and current_text:
                    sections[current_section] = '\n'.join(current_text).strip()
                    current_text = []
                current_section = matched_section
            elif line and current_section:
                current_text.append(line)

        # 마지막 섹션 저장
        if current_section and current_text:
            sections[current_section] = '\n'.join(current_text).strip()

        # 섹션이 제대로 분리되지 않은 경우 전체 텍스트를 문단으로 분할
        if not any(sections.values()):
            paragraphs = [p.strip() for p in story_text.split('\n\n') if p.strip()]
            section_keys = list(sections.keys())
            for i, para in enumerate(paragraphs[:4]):
                if i < len(section_keys):
                    sections[section_keys[i]] = para

        return sections

    def _get_default_story(self, pattern_info):
        """API 키가 없을 때 기본 스토리 반환"""
        name = pattern_info.get('korean_name', pattern_info['name'])
        origin = pattern_info['origin']
        period = pattern_info['period']

        return {
            "intro": f"{period} {origin}에서 시작된 {name} 패턴은\n독특한 역사적 배경을 가지고 있습니다.",
            "development": f"당시 장인들은 전통과 혁신을 결합하여\n이 아름다운 패턴을 만들어냈습니다.",
            "impact": f"이 패턴은 빠르게 퍼져나가며\n건축과 디자인 역사에 큰 영향을 미쳤습니다.",
            "conclusion": f"오늘날까지도 {name}은 시대를 초월한\n아름다움으로 사랑받고 있습니다."
        }

    def enhance_story(self, story_dict, style="emotional"):
        """
        기존 스토리를 더 감성적으로 개선

        Args:
            story_dict: 스토리 dict
            style: 스타일 (emotional, dramatic, poetic)

        Returns:
            dict: 개선된 스토리
        """
        if not self.client:
            return story_dict

        full_story = f"""
{story_dict['intro']}

{story_dict['development']}

{story_dict['impact']}

{story_dict['conclusion']}
"""

        prompt = f"""
다음 스토리를 더 {style} 스타일로 다시 작성해주세요.
구체적인 세부사항과 감성적인 표현을 추가하되, 전체 구조와 핵심 메시지는 유지하세요.

원본:
{full_story}

개선 요구사항:
- 더 구체적인 인물명, 장소, 디테일 추가
- 독자의 감성을 자극하는 표현 사용
- 문장을 더 시적으로 다듬기
- 4개 문단 구조 유지
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "당신은 스토리 편집자입니다."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9
            )

            enhanced_text = response.choices[0].message.content
            return self._parse_story(enhanced_text)

        except Exception as e:
            print(f"⚠️  스토리 개선 중 오류: {e}")
            return story_dict


def test_story_generator():
    """테스트 함수"""
    generator = PatternStoryGenerator()

    test_pattern = {
        "name": "HERRINGBONE",
        "korean_name": "헤링본",
        "origin": "로마 제국",
        "period": "기원전 1세기",
        "keywords": ["도로", "물고기 뼈", "베르사유", "내구성"]
    }

    print("📖 스토리 생성 중...")
    story = generator.generate_story(test_pattern)

    print("\n=== 생성된 스토리 ===\n")
    print("[도입]")
    print(story["intro"])
    print("\n[전개]")
    print(story["development"])
    print("\n[영향]")
    print(story["impact"])
    print("\n[결론]")
    print(story["conclusion"])


if __name__ == "__main__":
    test_story_generator()
