import csv

# 统计评论数量
with open(r'd:\kaifa\Python\python\bilibili\BV1Fmc4zFEwe评论数据_1000条_清洗版.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    rows = list(reader)
    total_comments = len(rows) - 1  # 减去表头

print(f"最终爬取到 {total_comments} 条评论")

# 显示前3条评论内容
if total_comments > 0:
    print("\n前3条评论内容:")
    for i, row in enumerate(rows[1:4]):  # 跳过表头，取前3行
        print(f"{i+1}. {row[4]}")  # 评论内容在第5列（索引4）