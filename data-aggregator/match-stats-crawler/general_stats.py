
import asyncio
import json
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

from clients import Clients
from mongo.schemas import MatchGeneralStats

mongo_client = Clients.get_mongo_client()


async def convert_to_number(text_value: str) -> int | float | str:
    try:
        return int(text_value)
    except ValueError:
        try:
            return float(text_value)
        except ValueError:
            return text_value


async def get_stats_data(driver: webdriver.Chrome, title: str, time: str):
    print(f"--- BẮT ĐẦU LẤY DỮ LIỆU THỐNG KÊ: {title} ---")
    print(f"Đang chờ 1 giây để dữ liệu bảng '{title}' cập nhật...")
    await asyncio.sleep(1)
    print("Bắt đầu trích xuất dữ liệu...")

    stat_rows = driver.find_elements(By.CSS_SELECTOR, f"[class^='Opta-{title.lower()}_']")
    print(f"Tìm thấy {len(stat_rows)} mục thống kê (hàng) của bảng '{title}'.")
    stats_data_dict = {}

    for row in stat_rows:
        try:
            full_class = row.get_attribute('class')
            stat_name = full_class.split('_', 1)[1]
            val1_str = row.find_element(By.CSS_SELECTOR, ".Opta-Home").text
            val2_str = row.find_element(By.CSS_SELECTOR, ".Opta-Away").text
            val1 = await convert_to_number(val1_str)
            val2 = await convert_to_number(val2_str)
            stats_data_dict[stat_name] = (val1, val2)
        except Exception:
            pass

    print(f"Dữ liệu thống kê của bảng '{title}' tại thời điểm '{time}': {stats_data_dict}")
    # with open(f"{title}_stats_at_{time}.json", "w", encoding="utf-8") as f:

    #     json.dump(stats_data_dict, f, ensure_ascii=False, indent=4)
    try:
        general_stats_record = MatchGeneralStats(
            time_in_match=time,
            possession=(stats_data_dict["possession"][0], stats_data_dict["possession"][1]),
            possession_lost_defensive=(stats_data_dict["possession_lost_defensive"][0], stats_data_dict["possession_lost_defensive"][1]),
            possession_lost_midfield=(stats_data_dict["possession_lost_midfield"][0], stats_data_dict["possession_lost_midfield"][1]),
            duels=(stats_data_dict["duels"][0], stats_data_dict["duels"][1]),
            duels_accuracy=(stats_data_dict["duels_accuracy"][0], stats_data_dict["duels_accuracy"][1]),
            aerial_duels=(stats_data_dict["aerial_duels"][0], stats_data_dict["aerial_duels"][1]),
            aerial_duels_accuracy=(stats_data_dict["aerial_duels_accuracy"][0], stats_data_dict["aerial_duels_accuracy"][1]),
            dribbles_success=(stats_data_dict["dribbles_success"][0], stats_data_dict["dribbles_success"][1]),
            fouls_won=(stats_data_dict["fouls_won"][0], stats_data_dict["fouls_won"][1]),
            offsides=(stats_data_dict["offsides"][0], stats_data_dict["offsides"][1]),
            corners_won=(stats_data_dict["corners_won"][0], stats_data_dict["corners_won"][1]),
        )
        await general_stats_record.insert()
        print(f"Đã lưu dữ liệu thống kê chung vào MongoDB cho thời điểm '{time}'.")
    except Exception as e:
        print(f"LỖI khi lưu dữ liệu thống kê chung vào MongoDB: {e}")
    return stats_data_dict


async def hold_and_slowly_drag_end(
    driver: webdriver.Chrome,
    wait: WebDriverWait[webdriver.Chrome],
    title: str,
    pixel_per_step: int = -1,
    delay_per_step: float = 0.5,
):
    # steps = 20
    match_stats_data = []
    try:
        # 1. Định nghĩa các selector
        end_selector = ".Opta-Dragger.Opta-Dragger-end"
        start_selector = ".Opta-Dragger.Opta-Dragger-start" # Cần thêm selector của START
        end_text_selector = ".Opta-TimeBox.Opta-end text"

        # 2. Tìm cả hai phần tử
        end_element = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, end_selector))
        )
        start_element = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, start_selector))
        )
        print("THÀNH CÔNG! Đã tìm thấy phần tử START và END.")
        
        # 3. Lấy tọa độ X ban đầu
        # Dùng .location['x'] sẽ trả về tọa độ X (là số nguyên)
        target_x = start_element.location['x']
        current_x = end_element.location['x']
        print(f"Vị trí X ban đầu (End): {current_x} | Vị trí X mục tiêu (Start): {target_x}")

        # 4. Nhấn và giữ
        actions = ActionChains(driver)
        actions.click_and_hold(end_element).pause(1).perform()
        print("Đã nhấn và giữ nút END.")

        # 5. Lấy dữ liệu tại vị trí BAN ĐẦU
        try:
            current_time_text = driver.find_element(By.CSS_SELECTOR, end_text_selector).text
            print(f"    -> Thời gian END ban đầu: {current_time_text}")
            match_stats_data.append({current_time_text: await get_stats_data(driver=driver, title=title, time=current_time_text)})
        except Exception as e:
            print(f"    -> Không thể đọc text thời gian ban đầu: {e}")

        # 6. Vòng lặp WHILE mới (thay thế cho 'for i in range(steps)')
        loop_count = 0
        max_loops = 1000 # Phanh an toàn: (1546 - 306) / 2 = 620. 1000 là quá đủ.
        while current_x > target_x and loop_count < max_loops:
            loop_count += 1
            print(f"\n  Bước kéo {loop_count} (current_x: {current_x}, target_x: {target_x}):")
            
            # 7. Di chuyển
            ActionChains(driver).move_by_offset(pixel_per_step, 0).perform()
            print(f"    -> Đã di chuyển {pixel_per_step}px.")
            
            # 8. Chờ
            await asyncio.sleep(delay_per_step)
            
            # 9. CẬP NHẬT VỊ TRÍ X MỚI (Rất quan trọng)
            # Thuộc tính .location sẽ gọi lại WebDriver để lấy vị trí mới
            current_x = end_element.location['x']

            # 10. Tìm và in text MỚI, sau đó cào dữ liệu
            try:
                current_time_text = driver.find_element(By.CSS_SELECTOR, end_text_selector).text
                print(f"    -> Thời gian END hiện tại: {current_time_text} (X: {current_x})")
                match_stats_data.append({current_time_text: await get_stats_data(driver=driver, title=title, time=current_time_text)})
            except Exception as e:
                print(f"    -> Không thể đọc text thời gian hiện tại: {e}")

            
        # 11. Thả chuột
        ActionChains(driver).release().perform()
        print("\nĐã thả chuột. Hoàn thành kéo chậm.")
        
        if loop_count >= max_loops:
            print("CẢNH BÁO: Đã đạt số vòng lặp tối đa. Buộc dừng.")
        else:
            print(f"Đã kéo đến vị trí mong muốn. (X cuối cùng: {current_x})")
            
        print("--- KẾT THÚC HÀM: ham_keo_thanh_end ---\n")
        
    except Exception as e:
        print(f"LỖI trong hàm ham_keo_thanh_end: {e}")
        raise
    finally:
        # 7. Ghi file JSON cuối cùng
        print(f"Đang lưu tất cả dữ liệu thống kê trận đấu vào 'match_stats_data_{title}.json'...")
        # with open(f"match_stats_data_{title}.json", "w", encoding="utf-8") as f:
        #     json.dump(match_stats_data, f, ensure_ascii=False, indent=4)
        print("Đã lưu dữ liệu thành công.")


async def main():

    # 1. Thiết lập trình duyệt
    options = Options()
    # options.add_argument("--start-maximized")
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    
    print("Đang khởi động trình duyệt Chrome (chế độ toàn màn hình)...")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    print("Đã khởi động thành công.")

    url = "https://dataviz.theanalyst.com/opta-football-match-centre/?competitionId=5&seasonId=2025&matchId=2601848#tab-team-stats"

    await mongo_client.initialize()
    
    try:
        # 2. Mở trang web
        print(f"Đang truy cập trang web: {url}")
        driver.get(url)
        
        # 3. Khởi tạo WebDriverWait
        timeout = 30 
        wait = WebDriverWait(driver, timeout)
            
        try:
            print("\n--- BẮT ĐẦU: Click tab 'General' ---")
            # Chờ cho đến khi tab có thể click được
            tab = wait.until(
                EC.element_to_be_clickable((By.LINK_TEXT, "General"))
            )
                
            # Click vào tab
            tab.click()

            # In ra xác nhận
            print(f"Đã click vào tab: '{tab.text}'")
                
            # Chờ 1 giây để ổn định (nếu có JS)
            time.sleep(1)
                
        except Exception as e:
            print(f"LỖI: Không thể click vào tab 'General'. {e}")
            raise # Dừng script nếu không click được
        print("--- KẾT THÚC: Click tab 'General' ---\n")
        # --- KẾT THÚC BƯỚC MỚI ---

        await hold_and_slowly_drag_end(driver=driver, wait=wait, title="General")

        print("--- KẾT THÚC HÀM: main ---\n")
    except Exception as e:
        print(f"LỖI trong hàm main: {e}")
    finally:
        driver.quit()
        print("Đã đóng trình duyệt.")

if __name__ == "__main__":
    asyncio.run(main())
    print("Trích xuất dữ liệu hoàn tất.")
