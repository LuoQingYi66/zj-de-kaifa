import os,shutil,time
print('开始处理备份文件并清洗')
bk='BV19E41197Kc_断点续爬.csv'
dst='BV19E41197Kc评论数据_1000条.csv'
# 尝试移动备份文件到目标文件，带重试
if not os.path.exists(bk):
    print('备份文件不存在:', bk)
else:
    moved=False
    for i in range(5):
        try:
            if os.path.exists(dst):
                try:
                    os.remove(dst)
                except Exception as e:
                    print('删除已存在目标文件失败（忽略）:', e)
            shutil.move(bk,dst)
            print('移动成功:', dst)
            moved=True
            break
        except Exception as e:
            print(f'移动尝试 {i+1} 失败:', e)
            time.sleep(1)
    if not moved:
        print('无法移动备份文件，请手动检查并确保没有其他程序占用该文件')

# 如果目标文件存在，进行清洗
if os.path.exists(dst):
    try:
        import pandas as pd
        df = pd.read_csv(dst, encoding='utf-8-sig')
        orig = len(df)
        df = df.drop_duplicates(subset=['评论ID'], keep='first')
        df_clean = df[(df['评论长度'] > 0) & (df['发布小时'] != -1)].reset_index(drop=True)
        out = dst.replace('.csv','_清洗版.csv')
        df_clean.to_csv(out, index=False, encoding='utf-8-sig')
        print(f'清洗完成：原始 {orig} 条，清洗后 {len(df_clean)} 条')
        print('清洗文件：', out)
    except Exception as e:
        print('清洗失败：', e)
else:
    print('目标文件不存在，无法清洗')
