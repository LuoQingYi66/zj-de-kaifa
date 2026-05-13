def extract_oid(self, url):
    """从URL中提取视频OID"""
    try:
        # 默认目标视频（来自用户指定的链接）
        DEFAULT_BV = 'BV19E41197Kc'
        DEFAULT_AID = 69241910

        # 提取BV号
        bv_match = re.search(r'BV\w+', url)
        if bv_match:
            bv = bv_match.group()
            print(f"✓ 识别到视频BV号: {bv}")
            # 若识别到的BV与默认BV一致，直接返回已知OID，避免额外请求
            if bv == DEFAULT_BV:
                print(f"✓ 使用默认映射：{bv} -> OID {DEFAULT_AID}")
                return DEFAULT_AID
            
            # 通过B站API将BV号转换为OID
            convert_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bv}"
            response = self.session.get(convert_url, headers=self.headers, timeout=10)
            data = response.json()
            
            if data['code'] == 0:
                oid = data['data']['aid']
                print(f"✓ 成功获取OID: {oid}")
                return oid
    except Exception as e:
        print(f"✗ 提取OID失败: {e}")
    return None

def clean_text(self, text):
    """清洗评论文本"""
    if not text:
        return ""
    # 移除换行符
    text = text.replace('\n', ' ').replace('\r', ' ')
    # 移除多余空白
    text = re.sub(r'\s+', ' ', text).strip()
    # 移除特殊emoji和控制字符
    text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    return text

def fetch_comments(self, oid, target_count=1000):
    """爬取评论数据"""
    api_url = "https://api.bilibili.com/x/v2/reply"
    page = 1
    
    print(f"\n开始爬取评论，目标数量: {target_count}条\n")
    
    while len(self.comments) < target_count:
        try:
            params = {
                'type': 1,
                'oid': oid,
                'sort': 2,  # 按热度排序
                'ps': 20,   # 每页20条
                'pn': page,
                'nohot': 0
            }
            
            print(f"正在爬取第 {page} 页...")
            response = self.session.get(api_url, params=params, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                print(f"✗ 请求失败，状态码: {response.status_code}")
                break
            
            data = response.json()
            
            # 检查返回状态
            if data['code'] != 0:
                print(f"✗ API返回错误: {data.get('message', '未知错误')}")
                break
            
            # 提取评论
            replies = data.get('data', {}).get('replies', [])
            
            if not replies:
                print("✓ 已爬取全部评论")
                break
            
            for reply in replies:
                if len(self.comments) >= target_count:
                    break
                
                try:
                    comment = {
                        'user': reply['member']['uname'],
                        'content': self.clean_text(reply['content']['message']),
                        'likes': reply['like'],
                        'time': reply['ctime'],
                        'replies_count': reply['rcount']
                    }
                    self.comments.append(comment)
                except KeyError as e:
                    print(f"⚠ 数据字段缺失: {e}")
                    continue
            
            print(f"✓ 已累计爬取 {len(self.comments)} 条评论")
            
            # 防止被封IP，设置延迟
            time.sleep(2)
            page += 1
            
        except requests.exceptions.Timeout:
            print("✗ 请求超时，等待后重试...")
            time.sleep(5)
            continue
        except requests.exceptions.ConnectionError:
            print("✗ 网络连接失败，等待后重试...")
            time.sleep(5)
            continue
        except json.JSONDecodeError:
            print("✗ JSON解析失败")
            break
        except Exception as e:
            print(f"✗ 发生错误: {e}")
            break
    
    return self.comments

def clean_data(self):
    """数据清洗"""
    print("\n开始数据清洗...")
    
    # 转换为DataFrame
    df = pd.DataFrame(self.comments)
    
    # 去重
    initial_count = len(df)
    df.drop_duplicates(subset=['content'], inplace=True)
    print(f"✓ 去重完成: {initial_count} → {len(df)} 条")
    
    # 移除空评论
    df = df[df['content'].str.len() > 0]
    print(f"✓ 移除空评论: {len(df)} 条")
    
    # 重置索引
    df.reset_index(drop=True, inplace=True)
    
    return df

def save_to_csv(self, df, filename='bilibili_comments.csv'):
    """保存为CSV文件"""
    try:
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\n✓ 数据已成功保存到: {filename}")
        print(f"✓ 总计保存 {len(df)} 条评论")
        return True
    except Exception as e:
        print(f"✗ 保存失败: {e}")
        return False

def run(self, url, target_count=1000):
    """主程序"""
    print("=" * 50)
    print("B站视频评论爬虫 v1.0")
    print("=" * 50)
    
    # 提取OID
    oid = self.extract_oid(url)
    if not oid:
        print("✗ 无法获取视频信息，程序退出")
        return False
    
    # 爬取评论
    self.fetch_comments(oid, target_count)
    
    if not self.comments:
        print("✗ 未爬取到任何评论")
        return False
    
    # 数据清洗
    df = self.clean_data()
    
    # 保存CSV
    success = self.save_to_csv(df)
    
    print("=" * 50)
    return success
