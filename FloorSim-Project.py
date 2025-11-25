from PIL import Image, ImageDraw
import random 
import datetime 
import os 

# --- 함수 정의 (핵심 로직은 동일) ---
def create_floor_simulation(
    texture_path,
    plank_width_mm,    # 마루 쪽의 실제 가로 너비 (190mm)
    plank_length_mm,   # 마루 쪽의 실제 세로 길이 (1200mm)
    offset_ratio,
    line_thickness_mm,
    output_width_mm,
    output_height_mm,
    pixels_per_mm=3    # 기본 해상도 3
):
    # 1. 픽셀 변환
    plank_width_px = int(plank_width_mm * pixels_per_mm)
    plank_length_px = int(plank_length_mm * pixels_per_mm)
    line_thickness_px = int(line_thickness_mm * pixels_per_mm)
    
    output_width_px = int(output_width_mm * pixels_per_mm)
    output_height_px = int(output_height_mm * pixels_per_mm)

    # 2. 이미지 로드
    original_texture = Image.open(texture_path).convert("RGB")
    texture_width, texture_height = original_texture.size

    # 3. 캔버스 생성
    final_image = Image.new("RGB", (output_width_px, output_height_px), color='grey')

    # 4. 재단 규칙: 190mm 간격 X 좌표 리스트
    valid_crop_starts_x = []
    for x in range(0, texture_width - plank_width_px + 1, plank_width_px):
        valid_crop_starts_x.append(x)
    
    if not valid_crop_starts_x:
        valid_crop_starts_x.append(0)

    # --- 5. 배치 알고리즘 (열 기준 채우기 & 2/3 엇갈림) ---
    current_x = 0
    col_index = 0 

    while current_x < output_width_px:
        
        # 엇갈림 계산 (2/3 배치)
        offset_px = int(plank_length_px * offset_ratio * col_index)
        start_y_shift = offset_px % plank_length_px
        
        if start_y_shift == 0:
            current_y = 0
        else:
            current_y = start_y_shift - plank_length_px

        # 세로 줄 채우기
        while current_y < output_height_px:
            
            src_x = random.choice(valid_crop_starts_x)
            src_y = random.randint(0, max(0, texture_height - plank_length_px))
            
            plank_img = original_texture.crop((src_x, src_y, src_x + plank_width_px, src_y + plank_length_px))
            
            paste_x = current_x + (line_thickness_px // 2)
            paste_y = current_y + (line_thickness_px // 2)
            
            # 화면 밖 잘라내기
            dest_x1 = max(0, paste_x)
            dest_y1 = max(0, paste_y)
            dest_x2 = min(output_width_px, paste_x + plank_width_px)
            dest_y2 = min(output_height_px, paste_y + plank_length_px)
            
            paste_w = dest_x2 - dest_x1
            paste_h = dest_y2 - dest_y1
            
            if paste_w > 0 and paste_h > 0:
                crop_x = dest_x1 - paste_x
                crop_y = dest_y1 - paste_y
                partial_plank = plank_img.crop((crop_x, crop_y, crop_x + paste_w, crop_y + paste_h))
                final_image.paste(partial_plank, (dest_x1, dest_y1))
            
            current_y += (plank_length_px + line_thickness_px)
            
        current_x += (plank_width_px + line_thickness_px)
        col_index += 1

    return final_image

# --- 실행 부분 (일괄 처리 로직 추가) ---
if __name__ == "__main__":
    # 1. 작업 폴더 설정
    base_folder = r"C:\Users\김인태\Desktop\FloorSim"
    
    # 2. 파라미터 설정
    plank_width = 190    
    plank_length = 1200  
    offset = 2/3         
    line_thickness = 1   
    output_width = 1260  
    output_height = 2500 
    resolution = 3       # 표준 해상도 3

    print(f"📂 작업 폴더: {base_folder}")
    print("---------------------------------------------------")

    # 3. 폴더 내의 모든 이미지 파일 찾기
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp') # 처리할 확장자 목록
    
    # 파일 목록 가져오기 (결과물 파일 'FloorSim_'은 제외하고 원본만 찾음)
    all_files = os.listdir(base_folder)
    target_files = [f for f in all_files if f.lower().endswith(image_extensions) and not f.startswith("FloorSim_")]

    if not target_files:
        print("❌ 처리할 이미지 파일이 없습니다.")
        exit()

    print(f"총 {len(target_files)}개의 이미지를 발견했습니다. 일괄 작업을 시작합니다.")

    # 4. 반복문으로 하나씩 처리
    for i, filename in enumerate(target_files, 1):
        input_path = os.path.join(base_folder, filename)
        print(f"\n[{i}/{len(target_files)}] 처리 중: {filename} ...")

        try:
            # 시뮬레이션 실행
            result = create_floor_simulation(
                input_path, 
                plank_width, plank_length, offset, line_thickness, 
                output_width, output_height, resolution
            )
            
            # 결과 저장 (원본 파일명 + 타임코드)
            file_name_no_ext = os.path.splitext(filename)[0] # 확장자 제거
            now_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            
            output_filename = f"FloorSim_{file_name_no_ext}_{now_str}.jpg"
            output_path = os.path.join(base_folder, output_filename)
            
            # DPI 설정 포함 저장
            dpi_val = int(resolution * 25.4)
            result.save(output_path, quality=95, dpi=(dpi_val, dpi_val))
            
            print(f"   ✅ 완료! 저장됨: {output_filename}")
            
        except Exception as e:
            print(f"   ❌ 실패 ({filename}): {e}")

    print("\n---------------------------------------------------")
    print("🎉 모든 작업이 완료되었습니다.")