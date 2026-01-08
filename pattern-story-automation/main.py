#!/usr/bin/env python3
"""
패턴 스토리 Instagram 자동화 메인 스크립트

사용법:
    python main.py --test           # 테스트 모드 (업로드 없이 이미지만 생성)
    python main.py --pattern 1      # 특정 패턴 ID로 포스팅
    python main.py --auto           # 자동 모드 (다음 패턴 자동 선택)
    python main.py --schedule       # 스케줄 모드 (예약 포스팅)
"""

import argparse
import json
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# 모듈 import
sys.path.append('src')
from image_generator import PatternSlideGenerator
from story_generator import PatternStoryGenerator
from instagram_poster import InstagramPoster


class PatternContentAutomation:
    """패턴 콘텐츠 자동화 메인 클래스"""

    def __init__(self):
        self.slide_generator = PatternSlideGenerator()
        self.story_generator = PatternStoryGenerator()
        self.instagram = InstagramPoster()
        self.patterns_db_path = "data/patterns_database.json"
        self.output_dir = "output"

        # 출력 디렉토리 생성
        os.makedirs(self.output_dir, exist_ok=True)

    def load_patterns(self):
        """패턴 데이터베이스 로드"""
        try:
            with open(self.patterns_db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ 패턴 데이터베이스를 찾을 수 없습니다: {self.patterns_db_path}")
            return []
        except json.JSONDecodeError as e:
            print(f"❌ JSON 파싱 오류: {e}")
            return []

    def save_patterns(self, patterns):
        """패턴 데이터베이스 저장"""
        with open(self.patterns_db_path, 'w', encoding='utf-8') as f:
            json.dump(patterns, f, ensure_ascii=False, indent=2)

    def get_next_pattern(self):
        """다음 포스팅할 패턴 가져오기"""
        patterns = self.load_patterns()
        for pattern in patterns:
            if not pattern.get('posted', False):
                return pattern
        return None

    def get_pattern_by_id(self, pattern_id):
        """ID로 특정 패턴 가져오기"""
        patterns = self.load_patterns()
        for pattern in patterns:
            if pattern['id'] == pattern_id:
                return pattern
        return None

    def create_content(self, pattern, use_ai_story=False):
        """
        패턴 콘텐츠 생성

        Args:
            pattern: 패턴 정보 dict
            use_ai_story: AI로 스토리 재생성 여부

        Returns:
            list: 생성된 슬라이드 이미지 경로 리스트
        """
        print(f"\n🎨 콘텐츠 생성 시작: {pattern['name']}")
        print("=" * 50)

        # 1. 스토리 준비
        if use_ai_story and self.story_generator.client:
            print("✍️  AI로 스토리 생성 중...")
            story = self.story_generator.generate_story(pattern)
        else:
            print("📖 기존 스토리 사용")
            story = pattern['story']

        # 2. 슬라이드 생성
        slide_paths = []

        # 슬라이드 1: 표지
        print("🖼️  슬라이드 1/5: 표지 생성 중...")
        slide1 = self.slide_generator.generate_cover_slide(
            pattern['name'],
            pattern['headline']
        )
        slide1_path = f"{self.output_dir}/{pattern['id']}_slide1_cover.jpg"
        slide1.save(slide1_path, quality=95)
        slide_paths.append(slide1_path)
        print(f"   ✅ 저장: {slide1_path}")

        # 슬라이드 2-4: 스토리
        story_parts = [
            story['intro'],
            story['development'],
            story['impact'] + "\n\n" + story['conclusion']
        ]

        for i, part in enumerate(story_parts, start=2):
            print(f"🖼️  슬라이드 {i}/5: 스토리 생성 중...")
            slide = self.slide_generator.generate_story_slide(part, i, 5)
            slide_path = f"{self.output_dir}/{pattern['id']}_slide{i}_story.jpg"
            slide.save(slide_path, quality=95)
            slide_paths.append(slide_path)
            print(f"   ✅ 저장: {slide_path}")

        # 슬라이드 5: 적용 사례 (텍스트만)
        print("🖼️  슬라이드 5/5: 적용 사례 생성 중...")
        application_text = f"✨ {pattern['korean_name']} 패턴이 적용된 공간들\n\n"
        application_text += f"• {pattern['origin']} 전통 건축\n"
        application_text += f"• 현대 인테리어 디자인\n"
        application_text += f"• 럭셔리 호텔 & 레스토랑"

        slide5 = self.slide_generator.generate_story_slide(application_text, 5, 5)
        slide5_path = f"{self.output_dir}/{pattern['id']}_slide5_application.jpg"
        slide5.save(slide5_path, quality=95)
        slide_paths.append(slide5_path)
        print(f"   ✅ 저장: {slide5_path}")

        print(f"\n✅ 총 {len(slide_paths)}개 슬라이드 생성 완료!\n")

        return slide_paths

    def create_caption(self, pattern):
        """Instagram 캡션 생성"""
        caption = f"{pattern['korean_name']}의 이야기 📖\n\n"
        caption += f"이 패턴에 담긴 역사를 알고 나면,\n"
        caption += f"당신의 공간이 달리 보일 거예요.\n\n"
        caption += f"저장하고 친구에게도 공유해주세요 ✨\n\n"
        caption += f"---\n"
        caption += f"#{pattern['period']} #{pattern['origin']}"

        return caption

    def post_to_instagram(self, pattern, slide_paths):
        """Instagram에 포스팅"""
        if not self.instagram.client:
            print("⚠️  Instagram 로그인 정보가 없어 업로드를 건너뜁니다.")
            return False

        caption = self.create_caption(pattern)
        hashtags = pattern.get('hashtags', [])

        print("\n📱 Instagram 업로드 중...")
        success = self.instagram.post_carousel(slide_paths, caption, hashtags)

        if success:
            # 데이터베이스 업데이트
            patterns = self.load_patterns()
            for p in patterns:
                if p['id'] == pattern['id']:
                    p['posted'] = True
                    p['posted_at'] = datetime.now().isoformat()
                    break
            self.save_patterns(patterns)
            print("✅ 데이터베이스 업데이트 완료")

        return success

    def run_test_mode(self, pattern_id=None):
        """테스트 모드: 이미지만 생성"""
        print("\n🧪 테스트 모드 실행\n")

        if pattern_id:
            pattern = self.get_pattern_by_id(pattern_id)
            if not pattern:
                print(f"❌ 패턴 ID {pattern_id}를 찾을 수 없습니다.")
                return
        else:
            pattern = self.get_next_pattern()
            if not pattern:
                print("❌ 포스팅할 패턴이 없습니다.")
                return

        slide_paths = self.create_content(pattern, use_ai_story=False)

        print("=" * 50)
        print("✅ 테스트 완료!")
        print(f"\n생성된 파일:")
        for path in slide_paths:
            print(f"  - {path}")

    def run_post_mode(self, pattern_id=None):
        """실제 포스팅 모드"""
        print("\n📤 포스팅 모드 실행\n")

        if pattern_id:
            pattern = self.get_pattern_by_id(pattern_id)
            if not pattern:
                print(f"❌ 패턴 ID {pattern_id}를 찾을 수 없습니다.")
                return
        else:
            pattern = self.get_next_pattern()
            if not pattern:
                print("❌ 포스팅할 패턴이 없습니다.")
                return

        # 콘텐츠 생성
        slide_paths = self.create_content(pattern, use_ai_story=True)

        # Instagram 업로드
        success = self.post_to_instagram(pattern, slide_paths)

        if success:
            print("\n" + "=" * 50)
            print("🎉 포스팅 완료!")
            print(f"패턴: {pattern['korean_name']} ({pattern['name']})")
        else:
            print("\n" + "=" * 50)
            print("⚠️  포스팅 실패")


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(description='패턴 스토리 Instagram 자동화')
    parser.add_argument('--test', action='store_true', help='테스트 모드 (업로드 없이 이미지만 생성)')
    parser.add_argument('--pattern', type=int, help='특정 패턴 ID로 실행')
    parser.add_argument('--post', action='store_true', help='실제 Instagram 포스팅')

    args = parser.parse_args()

    automation = PatternContentAutomation()

    if args.test:
        automation.run_test_mode(args.pattern)
    elif args.post:
        automation.run_post_mode(args.pattern)
    else:
        print("사용법:")
        print("  python main.py --test           # 테스트 (이미지만 생성)")
        print("  python main.py --test --pattern 1   # 특정 패턴 테스트")
        print("  python main.py --post           # 실제 포스팅")
        print("  python main.py --post --pattern 1   # 특정 패턴 포스팅")


if __name__ == "__main__":
    main()
