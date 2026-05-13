import requests
import pandas as pd
from tqdm import tqdm
import time

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.bilibili.com/'
}

def get_bilibili_comments(aid, page_num=3):
    """爬取单个视频的评论数据"""
    comments = []
    
    for page in range(1, page_num+1):
        # B站评论API
        url = f'https://api.bilibili.com/x/v2/reply/main?mode=3&oid={aid}&pn={page}&ps=20'
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            data = response.json()
            
            if data['code'] != 0 or 'replies' not in data['data']:
                break
            
            for comment in data['data']['replies']:
                comment_info = {
                    '视频ID': aid,
                    '评论用户': comment['member']['uname'],
                    '评论内容': comment['content']['message'],
                    '评论点赞数': comment['like'],
                    '评论时间': pd.to_datetime(comment['ctime'], unit='s').strftime('%Y-%m-%d %H:%M:%S')
                }
                comments.append(comment_info)
            
            time.sleep(1)
            
        except Exception as e:
            print(f"视频{aid}第{page}页评论爬取出错：{str(e)}")
            continue
    
    return comments

# 从之前爬取的视频数据中取前10个视频爬评论（足够分析）
if __name__ == '__main__':
    # 读取视频数据
    video_df = pd.read_csv(f'bilibili_{4}_video_data.csv', encoding='utf-8-sig')
    all_comments = []
    
    # 爬取前10个视频的评论
    for aid in tqdm(video_df['视频ID'].head(10), desc="爬取评论数据"):
        comment_data = get_bilibili_comments(aid)
        all_comments.extend(comment_data)
    
    # 保存评论数据
    comment_df = pd.DataFrame(all_comments)
    comment_df.to_csv('bilibili_comment_data.csv', index=False, encoding='utf-8-sig')
    print(f"评论爬取完成！共获取{len(all_comments)}条评论数据")