from DrissionPage import ChromiumPage
import time
import random
import csv

# 1. 初始化
page = ChromiumPage()
keyword = "贵州小薇远嫁台湾省"  # 搜尋關鍵字
target_count = 100
search_url = f'https://www.douyin.com/search/{keyword}?type=video'

# 2. 準備 CSV 檔案
csv_file = open(f'douyin_{keyword}_results.csv', 'w', encoding='utf-8-sig', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['序號', '影片ID', '標題', '影片連結']) # 寫入表頭

# 3. 監聽與前往
page.listen.start('aweme/v1/web/search/item')
page.get(search_url)
print(f"🚀 開始抓取關鍵字: {keyword}")

results_count = 0
video_ids = set()

try:
    while results_count < target_count:
        # 模擬真人隨機捲動
        page.scroll.down(random.randint(700, 1000))
        time.sleep(random.uniform(1.5, 2.5))
        
        res = page.listen.wait(timeout=4)
        if not res:
            if page.ele('text:驗證碼') or page.ele('.captcha_verify_container'):
                print("⚠️ 觸發驗證碼！請手動滑動...")
                input("完成後請按 Enter 繼續...")
                continue
            print("⏳ 等待數據中...")
            continue

        data = res.response.body
        if isinstance(data, dict):
            items = data.get('data', [])
            for item in items:
                if 'aweme_info' in item:
                    video = item['aweme_info']
                    v_id = video.get('aweme_id')
                    
                    if v_id and v_id not in video_ids:
                        video_ids.add(v_id)
                        desc = video.get('desc', '無標題').replace('\n', ' ')
                        
                        # 構造影片網頁連結
                        video_url = f"https://www.douyin.com/video/{v_id}"
                        
                        results_count += 1
                        # 寫入 CSV
                        csv_writer.writerow([results_count, v_id, desc, video_url])
                        print(f"✅ {results_count}. {desc[:20]}...")
                        
                        if results_count >= target_count:
                            break
            
            print(f"📊 目前進度: {results_count}/{target_count}")

except Exception as e:
    print(f"❌ 發生錯誤: {e}")

finally:
    csv_file.close()
    page.listen.stop()
    print(f"\n🎉 抓取完成！數據已存入: douyin_{keyword}_results.csv")
    page.quit()