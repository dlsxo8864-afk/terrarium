"""
인스타그램 캐러셀 슬라이드 이미지 생성 모듈
패턴 스토리를 시각적으로 표현하는 5개 슬라이드 생성
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import textwrap
import os


class PatternSlideGenerator:
    """패턴 스토리 슬라이드 생성기"""

    def __init__(self, assets_path="assets"):
        self.assets_path = assets_path
        self.slide_size = (1080, 1080)

        # 브랜드 컬러
        self.colors = {
            "primary": (40, 40, 40),      # 진한 회색 (텍스트)
            "secondary": (250, 248, 240),  # 아이보리 (배경)
            "accent": (180, 150, 120),     # 베이지 (강조)
            "overlay": (0, 0, 0, 120)      # 반투명 검정
        }

        # 폰트 경로 (시스템 폰트 사용 또는 다운로드 필요)
        self.fonts = self._load_fonts()

    def _load_fonts(self):
        """폰트 로드 (기본 폰트로 대체 가능)"""
        try:
            return {
                "title": ImageFont.truetype("assets/fonts/NotoSansKR-Bold.ttf", 100),
                "subtitle": ImageFont.truetype("assets/fonts/NotoSansKR-Medium.ttf", 40),
                "body": ImageFont.truetype("assets/fonts/NotoSerifKR-Regular.ttf", 36),
                "small": ImageFont.truetype("assets/fonts/NotoSansKR-Regular.ttf", 28)
            }
        except:
            # 폰트 파일이 없을 경우 기본 폰트 사용
            print("⚠️  커스텀 폰트를 찾을 수 없습니다. 기본 폰트를 사용합니다.")
            default_font = ImageFont.load_default()
            return {
                "title": default_font,
                "subtitle": default_font,
                "body": default_font,
                "small": default_font
            }

    def generate_cover_slide(self, pattern_name, headline, pattern_image_path=None):
        """
        슬라이드 1: 표지 생성

        Args:
            pattern_name: 패턴 이름 (영문 대문자)
            headline: 헤드카피
            pattern_image_path: 패턴 배경 이미지 경로 (옵션)

        Returns:
            PIL.Image: 생성된 슬라이드 이미지
        """
        # 배경 이미지 로드 또는 단색 배경 생성
        if pattern_image_path and os.path.exists(pattern_image_path):
            img = Image.open(pattern_image_path).resize(self.slide_size)
            # 약간 어둡게 오버레이
            overlay = Image.new('RGBA', self.slide_size, self.colors["overlay"])
            img = img.convert('RGBA')
            img = Image.alpha_composite(img, overlay)
            img = img.convert('RGB')
        else:
            # 기본 그라디언트 배경
            img = self._create_gradient_background()

        draw = ImageDraw.Draw(img)

        # 패턴 이름 (중앙 상단)
        title_bbox = draw.textbbox((0, 0), pattern_name, font=self.fonts["title"])
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (1080 - title_width) // 2

        draw.text(
            (title_x, 380),
            pattern_name,
            fill=self.colors["primary"],
            font=self.fonts["title"]
        )

        # 헤드카피 (중앙 하단)
        wrapped_headline = textwrap.fill(headline, width=20)
        subtitle_bbox = draw.textbbox((0, 0), wrapped_headline, font=self.fonts["subtitle"])
        subtitle_height = subtitle_bbox[3] - subtitle_bbox[1]

        draw.multiline_text(
            (540, 580),
            wrapped_headline,
            fill=self.colors["primary"],
            font=self.fonts["subtitle"],
            anchor="mm",
            align="center"
        )

        return img

    def generate_story_slide(self, story_text, slide_number, total_slides=5):
        """
        슬라이드 2-4: 스토리 텍스트 슬라이드 생성

        Args:
            story_text: 스토리 본문
            slide_number: 현재 슬라이드 번호
            total_slides: 전체 슬라이드 수

        Returns:
            PIL.Image: 생성된 슬라이드 이미지
        """
        # 미니멀한 배경
        img = Image.new('RGB', self.slide_size, color=self.colors["secondary"])
        draw = ImageDraw.Draw(img)

        # 텍스트 영역 정의
        text_area_width = 900
        x_start = (1080 - text_area_width) // 2
        y_start = 250

        # 줄바꿈 처리
        wrapped_text = textwrap.fill(story_text, width=24)

        # 텍스트 그리기
        draw.multiline_text(
            (x_start, y_start),
            wrapped_text,
            fill=self.colors["primary"],
            font=self.fonts["body"],
            spacing=18
        )

        # 슬라이드 번호 (하단 중앙)
        page_indicator = f"{slide_number}/{total_slides}"
        draw.text(
            (540, 980),
            page_indicator,
            fill=(150, 150, 150),
            font=self.fonts["small"],
            anchor="mm"
        )

        # 장식 요소 (상단 라인)
        draw.line([(90, 180), (990, 180)], fill=self.colors["accent"], width=3)

        return img

    def generate_application_slide(self, image_paths, caption="오늘날 이렇게 살아있습니다"):
        """
        슬라이드 5: 적용 사례 이미지 콜라주

        Args:
            image_paths: 적용 사례 이미지 경로 리스트 (3개)
            caption: 캡션 텍스트

        Returns:
            PIL.Image: 생성된 슬라이드 이미지
        """
        canvas = Image.new('RGB', self.slide_size, color='white')

        # 레이아웃: 상단 큰 이미지, 하단 2개 작은 이미지
        if len(image_paths) >= 1 and os.path.exists(image_paths[0]):
            # 상단 이미지
            img1 = Image.open(image_paths[0])
            img1 = self._resize_and_crop(img1, (1060, 680))
            canvas.paste(img1, (10, 10))

        # 하단 이미지 2개
        for i, img_path in enumerate(image_paths[1:3]):
            if os.path.exists(img_path):
                img = Image.open(img_path)
                img = self._resize_and_crop(img, (520, 370))
                canvas.paste(img, (10 + i * 530, 700))

        # 캡션 오버레이
        draw = ImageDraw.Draw(canvas)

        # 반투명 배경
        overlay = Image.new('RGBA', self.slide_size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        overlay_draw.rectangle([(0, 30), (1080, 110)], fill=(0, 0, 0, 150))
        canvas = canvas.convert('RGBA')
        canvas = Image.alpha_composite(canvas, overlay)
        canvas = canvas.convert('RGB')

        # 텍스트
        draw = ImageDraw.Draw(canvas)
        draw.text(
            (540, 70),
            caption,
            fill=(255, 255, 255),
            font=self.fonts["subtitle"],
            anchor="mm"
        )

        return canvas

    def _create_gradient_background(self):
        """그라디언트 배경 생성"""
        img = Image.new('RGB', self.slide_size, color=self.colors["secondary"])
        draw = ImageDraw.Draw(img)

        # 간단한 비네팅 효과
        for i in range(200):
            alpha = int(255 * (i / 200) * 0.3)
            color = (
                self.colors["secondary"][0] - alpha,
                self.colors["secondary"][1] - alpha,
                self.colors["secondary"][2] - alpha
            )
            draw.ellipse([i, i, 1080-i, 1080-i], outline=color)

        return img

    def _resize_and_crop(self, img, target_size):
        """이미지를 비율 유지하며 크롭"""
        img_ratio = img.width / img.height
        target_ratio = target_size[0] / target_size[1]

        if img_ratio > target_ratio:
            # 이미지가 더 넓음 - 높이 기준으로 리사이즈
            new_height = target_size[1]
            new_width = int(new_height * img_ratio)
            img = img.resize((new_width, new_height), Image.LANCZOS)
            # 중앙 크롭
            left = (new_width - target_size[0]) // 2
            img = img.crop((left, 0, left + target_size[0], target_size[1]))
        else:
            # 이미지가 더 좁음 - 너비 기준으로 리사이즈
            new_width = target_size[0]
            new_height = int(new_width / img_ratio)
            img = img.resize((new_width, new_height), Image.LANCZOS)
            # 중앙 크롭
            top = (new_height - target_size[1]) // 2
            img = img.crop((0, top, target_size[0], top + target_size[1]))

        return img


def test_generator():
    """테스트 함수"""
    generator = PatternSlideGenerator()

    # 테스트 슬라이드 생성
    slide1 = generator.generate_cover_slide("HERRINGBONE", "로마 군인들이 걸었던 그 길")
    slide1.save("output/test_cover.jpg", quality=95)

    story = "기원전 1세기, 로마 제국의 도로 건설자들은 고민에 빠졌습니다.\n무거운 전차와 군대가 지나가도 무너지지 않는 길을 만들려면?"
    slide2 = generator.generate_story_slide(story, 2, 5)
    slide2.save("output/test_story.jpg", quality=95)

    print("✅ 테스트 이미지 생성 완료!")


if __name__ == "__main__":
    test_generator()
