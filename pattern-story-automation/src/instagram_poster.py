"""
Instagram 자동 포스팅 모듈
instagrapi를 사용한 캐러셀 포스트 업로드
"""

import os
from instagrapi import Client
from datetime import datetime
import time


class InstagramPoster:
    """Instagram 자동 포스팅 클래스"""

    def __init__(self, username=None, password=None):
        """
        Args:
            username: Instagram 사용자명 (없으면 환경변수에서 로드)
            password: Instagram 비밀번호 (없으면 환경변수에서 로드)
        """
        self.username = username or os.getenv("INSTAGRAM_USERNAME")
        self.password = password or os.getenv("INSTAGRAM_PASSWORD")

        if not self.username or not self.password:
            print("⚠️  Instagram 계정 정보가 설정되지 않았습니다.")
            print("   환경변수 INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD를 설정하세요.")
            self.client = None
        else:
            self.client = Client()
            self._login()

    def _login(self):
        """Instagram 로그인"""
        try:
            print(f"📱 Instagram 로그인 중... (@{self.username})")

            # 세션 파일 확인
            session_file = f"config/instagram_session_{self.username}.json"

            if os.path.exists(session_file):
                print("   기존 세션 로드 중...")
                self.client.load_settings(session_file)
                self.client.login(self.username, self.password)
                print("✅ 기존 세션으로 로그인 성공!")
            else:
                print("   새로운 로그인...")
                self.client.login(self.username, self.password)
                self.client.dump_settings(session_file)
                print("✅ 로그인 성공! (세션 저장됨)")

            return True

        except Exception as e:
            print(f"❌ 로그인 실패: {e}")
            self.client = None
            return False

    def post_carousel(self, image_paths, caption, hashtags=None):
        """
        캐러셀 포스트 업로드

        Args:
            image_paths: 이미지 파일 경로 리스트 (최대 10개)
            caption: 캡션 텍스트
            hashtags: 해시태그 리스트

        Returns:
            bool: 업로드 성공 여부
        """
        if not self.client:
            print("❌ Instagram 클라이언트가 초기화되지 않았습니다.")
            return False

        try:
            # 캡션 구성
            full_caption = self._build_caption(caption, hashtags)

            # 이미지 경로 검증
            valid_paths = []
            for path in image_paths:
                if os.path.exists(path):
                    valid_paths.append(path)
                else:
                    print(f"⚠️  이미지를 찾을 수 없음: {path}")

            if not valid_paths:
                print("❌ 업로드할 이미지가 없습니다.")
                return False

            print(f"📤 캐러셀 업로드 중... ({len(valid_paths)}개 이미지)")

            # 캐러셀 업로드
            media = self.client.album_upload(
                valid_paths,
                caption=full_caption
            )

            print(f"✅ 포스팅 성공! (Media ID: {media.pk})")
            return True

        except Exception as e:
            print(f"❌ 포스팅 실패: {e}")
            return False

    def post_single_image(self, image_path, caption, hashtags=None):
        """
        단일 이미지 포스트 업로드

        Args:
            image_path: 이미지 파일 경로
            caption: 캡션 텍스트
            hashtags: 해시태그 리스트

        Returns:
            bool: 업로드 성공 여부
        """
        if not self.client:
            print("❌ Instagram 클라이언트가 초기화되지 않았습니다.")
            return False

        try:
            if not os.path.exists(image_path):
                print(f"❌ 이미지를 찾을 수 없음: {image_path}")
                return False

            full_caption = self._build_caption(caption, hashtags)

            print(f"📤 이미지 업로드 중...")
            media = self.client.photo_upload(
                image_path,
                caption=full_caption
            )

            print(f"✅ 포스팅 성공! (Media ID: {media.pk})")
            return True

        except Exception as e:
            print(f"❌ 포스팅 실패: {e}")
            return False

    def _build_caption(self, caption, hashtags):
        """캡션과 해시태그 결합"""
        full_caption = caption

        if hashtags:
            # 해시태그 포맷팅
            hashtag_str = ' '.join([f"#{tag}" if not tag.startswith('#') else tag
                                   for tag in hashtags])
            full_caption += f"\n\n{hashtag_str}"

        return full_caption

    def schedule_post(self, image_paths, caption, hashtags, scheduled_time):
        """
        예약 포스팅 (실제로는 지정 시간에 대기 후 업로드)

        Args:
            image_paths: 이미지 경로 리스트
            caption: 캡션
            hashtags: 해시태그 리스트
            scheduled_time: datetime 객체

        Returns:
            bool: 성공 여부
        """
        now = datetime.now()

        if scheduled_time <= now:
            print("⚠️  예약 시간이 과거입니다. 즉시 포스팅합니다.")
            return self.post_carousel(image_paths, caption, hashtags)

        wait_seconds = (scheduled_time - now).total_seconds()
        print(f"⏰ {scheduled_time.strftime('%Y-%m-%d %H:%M')}에 포스팅 예약됨")
        print(f"   ({wait_seconds/3600:.1f}시간 대기)")

        time.sleep(wait_seconds)
        return self.post_carousel(image_paths, caption, hashtags)

    def get_account_info(self):
        """현재 계정 정보 조회"""
        if not self.client:
            return None

        try:
            user_id = self.client.user_id_from_username(self.username)
            user_info = self.client.user_info(user_id)

            return {
                "username": user_info.username,
                "full_name": user_info.full_name,
                "followers": user_info.follower_count,
                "following": user_info.following_count,
                "posts": user_info.media_count
            }
        except Exception as e:
            print(f"⚠️  계정 정보 조회 실패: {e}")
            return None

    def get_recent_posts(self, count=10):
        """최근 포스트 조회"""
        if not self.client:
            return []

        try:
            user_id = self.client.user_id_from_username(self.username)
            medias = self.client.user_medias(user_id, amount=count)

            posts = []
            for media in medias:
                posts.append({
                    "id": media.pk,
                    "caption": media.caption_text,
                    "likes": media.like_count,
                    "comments": media.comment_count,
                    "timestamp": media.taken_at
                })

            return posts
        except Exception as e:
            print(f"⚠️  포스트 조회 실패: {e}")
            return []


def test_poster():
    """테스트 함수 (실제 업로드 없이 검증)"""
    print("=== Instagram Poster 테스트 ===\n")

    # 계정 정보 없이 인스턴스 생성 테스트
    poster = InstagramPoster()

    if poster.client:
        print("✅ Instagram 클라이언트 초기화 성공")

        # 계정 정보 조회
        info = poster.get_account_info()
        if info:
            print(f"\n📊 계정 정보:")
            print(f"   사용자명: @{info['username']}")
            print(f"   팔로워: {info['followers']:,}")
            print(f"   포스트: {info['posts']:,}")
    else:
        print("⚠️  환경변수를 설정하면 실제 업로드가 가능합니다:")
        print("   INSTAGRAM_USERNAME=your_username")
        print("   INSTAGRAM_PASSWORD=your_password")


if __name__ == "__main__":
    test_poster()
