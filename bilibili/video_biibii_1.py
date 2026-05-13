import requests
import csv
import time
import os
from snownlp import SnowNLP

# ================= 核心配置（目标1000条） =================
TARGET_BVID = "BV1BK411L7DJ"  # 目标视频BV号
CSV_FILE = "BV1BK411L7DJ评论数据_1000条.csv"  # 最终保存文件
BACKUP_FILE = "评论数据_断点续爬.csv"  # 断点续爬备份文件
TARGET_COUNT = 1000  # 目标爬取条数
PAGE_SIZE = 20  # 每页20条（B站固定）
BASE_DELAY = 1.5  # 基础分页延迟（秒），比之前略高，降低反爬风险
RETRY_DELAY = 5  # 出错重试延迟（秒）
MAX_RETRY = 3  # 单页最大重试次数

# 请求头
headers = {
    "cookie": "buvid3=AAF0DA2A-0E54-731D-3B13-194433CD0B1B51732infoc; b_nut=1759488551; _uuid=1018C37A1-12AE-F595-8DF1-9FE8884C10DD145558infoc; buvid_fp=ecf51ba7b9318b716fe6087a95f30f75; buvid4=97C41BA2-0EF0-B842-381D-875FD65B351E53358-025100318-5ItWce3GMcHUlkWTel1xSg%3D%3D; enable_web_push=DISABLE; theme-tip-show=SHOWED; rpdid=|(J|k~mk~ll|0J'u~Y|RlYRku; theme-avatar-tip-show=SHOWED; theme-switch-show=SHOWED; DedeUserID=412808178; DedeUserID__ckMd5=bd7a8061ac12e328; home_feed_column=5; LIVE_BUVID=AUTO9817630383712018; CURRENT_QUALITY=80; hit-dyn-v2=1; share_source_origin=copy_web; bsource=share_source_copylink_web; bp_t_offset_412808178=1176210561042481152; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NzM0OTE0ODMsImlhdCI6MTc3MzIzMjIyMywicGx0IjotMX0.R8HhQu9TKplYoJFumnbzmDQMMBc9M8V-z8a41hCXUw4; bili_ticket_expires=1773491423; SESSDATA=c5811b76%2C1788784290%2Cccad2%2A32CjDQ2MlEp9kOR-3ghdG0h6Fk37UUWr43cFTbD3VxPF55gL1mqc6sdA-8pYtp42DWwNsSVmlLSXpJSzc1cHRLakJ2OXdJc1o1Q1ZYVFZQMmNsWlhBbzc5ZkRCc1NWSnpDajJyTnQ3WEc4VFNUTldPSVRLbXFQeGpONlctR2t5UUFWTTdmUnZBeXZBIIEC; bili_jct=322a29564f0b6fa58ede363cd255050f; browser_resolution=1699-935; sid=764xo6ic; CURRENT_FNVAL=4048; b_lsid=AB36AAA6_19CE252AFCD",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36 Edg/145.0.0.0",
    "referer": f"https://www.bilibili.com/video/{TARGET_BVID}/"  # 新增referer，模拟真实访问
}

def get_oid_by_bvid(bvid):
    """通过BV号获取评论接口需要的oid"""
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    for retry in range(MAX_RETRY):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data.get('code') == 0:
                return str(data['data']['aid'])
            else:
                print(f"获取oid失败（重试{retry+1}/{MAX_RETRY}）：{data.get('message')}")
                time.sleep(RETRY_DELAY)
        except Exception as e:
            print(f"获取oid出错（重试{retry+1}/{MAX_RETRY}）：{str(e)}")
            time.sleep(RETRY_DELAY)
    return None

def get_sentiment_label(text):
    """情感分析：正面/中性/负面

    使用 SnowNLP 对单条评论文本进行情感打分：
    - SnowNLP(text).sentiments 返回 0-1 之间的浮点数，越接近 1 越正面。
    - 这里采用阈值：>0.6 视为正面，<0.4 视为负面，介于两者为中性。
    - 若分析过程中发生异常（例如文本编码问题），捕获异常并返回中性，保证爬虫流程不中断。
    """
    try:
        s = SnowNLP(text)
        score = s.sentiments
        # 根据得分映射为三类标签
        return "正面" if score > 0.6 else ("负面" if score < 0.4 else "中性")
    except Exception:
        # 出错时保守返回中性，避免影响后续统计和可视化
        return "中性"

def get_like_range(like_num):
    """点赞数区间分组"""
    if like_num == 0:
        return "0赞"
    elif 1 <= like_num <= 10:
        return "1-10赞"
    elif 11 <= like_num <= 50:
        return "11-50赞"
    elif 51 <= like_num <= 100:
        return "51-100赞"
    else:
        return "100+赞"

def get_comment_len_range(len_num):
    """评论长度区间分组"""
    if len_num == 0:
        return "0字"
    elif 1 <= len_num <= 10:
        return "1-10字"
    elif 11 <= len_num <= 50:
        return "11-50字"
    elif 51 <= len_num <= 100:
        return "51-100字"
    else:
        return "100+字"

def load_existing_comments():
    """加载已爬取的评论（断点续爬）"""
    existing_ids = set()
    start_page = 1
    existing_count = 0
    
    if os.path.exists(BACKUP_FILE):
        try:
            with open(BACKUP_FILE, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    existing_ids.add(row['评论ID'])
                    start_page = max(start_page, int(row['页码']))
                existing_count = len(existing_ids)
                print(f"检测到断点续爬数据：已爬取{existing_count}条，从第{start_page+1}页开始")
        except Exception as e:
            print(f"加载断点数据失败：{str(e)}")
    return existing_ids, start_page, existing_count

def crawl_comments(oid):
    """爬取1000条评论（含断点续爬+去重）"""
    # 加载断点数据
    existing_ids, current_page, total_count = load_existing_comments()
    
    # 初始化CSV（断点续爬时追加，首次爬取时新建）
    is_new = total_count == 0
    f = open(file=BACKUP_FILE, mode='w' if is_new else 'a', encoding='utf-8-sig', newline='')
    fieldnames = [
        '评论ID', '昵称', '性别', '地区', '评论内容', '点赞数', '点赞数区间',
        '评论长度', '评论长度区间', '情感标签', '发布时间戳', '发布时间',
        '发布日期', '发布小时', '页码'
    ]
    csv_writer = csv.DictWriter(f, fieldnames=fieldnames)
    if is_new:
        csv_writer.writeheader()
    
    url = "https://api.bilibili.com/x/v2/reply"
    print(f"开始爬取1000条评论（当前累计：{total_count}条）...")
    
    while total_count < TARGET_COUNT:
        # 每页重试MAX_RETRY次
        page_success = False
        for retry in range(MAX_RETRY):
            params = {
                'oid': oid, 'type': '1', 'mode': '1',  # mode=1按时间排序，数据更多
                'pn': str(current_page), 'ps': str(PAGE_SIZE), 'plat': '1'
            }
            
            try:
                # 随机延迟（模拟真人操作）
                delay = BASE_DELAY + (current_page % 3) * 0.5
                time.sleep(delay)
                
                response = requests.get(url=url, params=params, headers=headers, timeout=15)
                response.raise_for_status()
                json_data = response.json()
                
                if json_data.get('code') != 0:
                    print(f"第{current_page}页接口异常（重试{retry+1}/{MAX_RETRY}）：{json_data.get('message')}")
                    time.sleep(RETRY_DELAY)
                    continue
                
                data = json_data.get('data', {})
                replies = data.get('replies', [])
                
                # 无更多评论，终止爬取
                if not replies:
                    print(f"第{current_page}页无更多评论，爬取终止")
                    page_success = True
                    break
                
                # 解析当前页评论（去重）
                page_count = 0
                for comment in replies:
                    comment_id = comment.get('rpid', '未知')
                    # 跳过已爬取的评论
                    if comment_id in existing_ids or comment_id == '未知':
                        continue
                    
                    # 提取字段
                    comment_text = comment['content'].get('message', '').strip()
                    like_num = comment.get('like', 0)
                    ctime = comment.get('ctime', 0)
                    comment_len = len(comment_text)
                    
                    dit = {
                        '评论ID': comment_id,
                        '昵称': comment['member'].get('uname', '未知'),
                        '性别': comment['member'].get('sex', '保密'),
                        '地区': comment['reply_control'].get('location', '未知').replace('IP属地', ''),
                        '评论内容': comment_text,
                        '点赞数': like_num,
                        '点赞数区间': get_like_range(like_num),
                        '评论长度': comment_len,
                        '评论长度区间': get_comment_len_range(comment_len),
                        '情感标签': get_sentiment_label(comment_text),
                        '发布时间戳': ctime,
                        '发布时间': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ctime)) if ctime else '未知',
                        '发布日期': time.strftime('%Y-%m-%d', time.localtime(ctime)) if ctime else '未知',
                        '发布小时': time.localtime(ctime).tm_hour if ctime else -1,
                        '页码': current_page
                    }
                    
                    # 写入数据
                    csv_writer.writerow(dit)
                    existing_ids.add(comment_id)
                    total_count += 1
                    page_count += 1
                    
                    # 达到目标条数，立即终止
                    if total_count >= TARGET_COUNT:
                        break
                
                print(f"第{current_page}页爬取完成（重试{retry+1}/{MAX_RETRY}）：新增{page_count}条，累计{total_count}条")
                page_success = True
                break
            
            except Exception as e:
                print(f"第{current_page}页爬取出错（重试{retry+1}/{MAX_RETRY}）：{str(e)}")
                time.sleep(RETRY_DELAY)
        
        # 单页多次重试失败，跳过该页
        if not page_success:
            print(f"第{current_page}页多次重试失败，跳过该页")
        
        # 达到目标条数或无更多评论，终止循环
        if total_count >= TARGET_COUNT or (page_success and not replies):
            break
        
        current_page += 1
    
    # 关闭文件，并重命名为最终文件
    f.close()
    if os.path.exists(BACKUP_FILE):
        os.rename(BACKUP_FILE, CSV_FILE)
    
    # 数据去重和清洗
    try:
        import pandas as pd
        df = pd.read_csv(CSV_FILE, encoding='utf-8-sig')
        # 去重（按评论ID）
        df = df.drop_duplicates(subset=['评论ID'], keep='first')
        # 过滤无效数据
        df_clean = df[
            (df['评论长度'] > 0) & 
            (df['发布小时'] != -1)
        ].reset_index(drop=True)
        # 保存清洗后的最终数据
        df_clean.to_csv(CSV_FILE.replace('.csv', '_清洗版.csv'), index=False, encoding='utf-8-sig')
        
        print(f"\n✅ 爬取完成！")
        print(f"原始爬取条数：{len(df)} 条")
        print(f"去重+清洗后有效条数：{len(df_clean)} 条")
        print(f"最终文件：{CSV_FILE.replace('.csv', '_清洗版.csv')}")
    except Exception as e:
        print(f"\n⚠️ 数据清洗失败：{str(e)}")
        print(f"原始爬取文件：{CSV_FILE}")

if __name__ == '__main__':
    # 第一步：获取oid
    oid = get_oid_by_bvid(TARGET_BVID)
    if oid:
        print(f"成功获取视频oid：{oid}")
        # 第二步：爬取1000条评论
        crawl_comments(oid)
    else:
        print("❌ 获取oid失败，无法爬取评论")