import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import jieba
from snownlp import SnowNLP
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体（解决乱码，论文必备）
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
video_df = pd.read_csv('bilibili_87_video_data.csv', encoding='utf-8-sig')
comment_df = pd.read_csv('bilibili_comment_data.csv', encoding='utf-8-sig')

# ====================== 1. 基础数据清洗 ======================
# 处理缺失值
video_df = video_df.fillna({'标签': '无标签'})
# 计算互动率（点赞+投币+收藏）/播放量
video_df['互动率'] = (video_df['点赞数'] + video_df['投币数'] * 2 + video_df['收藏数']) / video_df['播放量']
# 限制异常值（避免极端值影响）
video_df['互动率'] = video_df['互动率'].clip(0, 1)

# ====================== 2. 可视化分析（论文图表） ======================

# 图1：播放量/点赞数/投币数/收藏数分布（柱状图）
plt.figure(figsize=(12, 6))
metrics = ['播放量', '点赞数', '投币数', '收藏数']
# 取对数（解决数据分布不均）
log_metrics = [np.log10(video_df[metric] + 1) for metric in metrics]

x = np.arange(len(metrics))
width = 0.35
plt.bar(x, [np.mean(metric) for metric in log_metrics], width, label='均值（对数）')
plt.bar(x, [np.median(metric) for metric in log_metrics], width, label='中位数（对数）', bottom=[np.mean(metric) for metric in log_metrics])

plt.xlabel('核心指标')
plt.ylabel('数值（log10）')
plt.title('B站美食分区视频核心互动指标分布')
plt.xticks(x, metrics)
plt.legend()
plt.tight_layout()
plt.savefig('指标分布.png', dpi=300, bbox_inches='tight')  # 保存高清图，论文直接用
plt.show()

# 图2：标签词云（内容偏好分析）
# 合并所有标签
all_tags = ' '.join(video_df['标签'].tolist())
# 分词
tag_words = jieba.lcut(all_tags)
tag_text = ' '.join([word for word in tag_words if len(word) > 1])

# 生成词云
wc = WordCloud(
    font_path='simhei.ttf',  # 字体文件（需确保本地有）
    width=800, height=400,
    background_color='white',
    max_words=100,
    colormap='viridis'
).generate(tag_text)

plt.figure(figsize=(12, 6))
plt.imshow(wc, interpolation='bilinear')
plt.axis('off')
plt.title('B站美食分区视频标签词云（内容偏好）')
plt.tight_layout()
plt.savefig('标签词云.png', dpi=300, bbox_inches='tight')
plt.show()

# 图3：评论情感分析（饼图）
# 计算评论情感得分（0-1，越接近1越正面）
# 说明：使用 SnowNLP 进行中文情感倾向分析，
# SnowNLP(x).sentiments 返回一个 0-1 的浮点数，越接近 1 表示越正面，越接近 0 表示越负面。
# 这里对空文本或异常输入未做单独处理（SnowNLP 会对空字符串返回 0.5 左右），
# 若需要更健壮的处理，可在 lambda 中先判断文本有效性。
comment_df['情感得分'] = comment_df['评论内容'].apply(lambda x: SnowNLP(x).sentiments)
# 分类策略说明：将得分分为三类，阈值可按需要调整
# 正面（>0.6）、中性（0.4-0.6）、负面（<0.4）
comment_df['情感类型'] = pd.cut(
    comment_df['情感得分'],
    bins=[0, 0.4, 0.6, 1],
    labels=['负面', '中性', '正面']
)

# 统计情感分布
emotion_counts = comment_df['情感类型'].value_counts()
plt.figure(figsize=(8, 8))
plt.pie(
    emotion_counts.values,
    labels=emotion_counts.index,
    autopct='%1.1f%%',
    colors=['#ff9999', '#66b3ff', '#99ff99'],
    startangle=90
)
plt.title('B站美食分区视频评论情感分布')
plt.tight_layout()
plt.savefig('评论情感分布.png', dpi=300, bbox_inches='tight')
plt.show()

# 图4：发布时间分析（热力图）
# 提取发布小时
video_df['发布小时'] = pd.to_datetime(video_df['发布时间']).dt.hour
# 统计各小时发布数量
hour_counts = video_df['发布小时'].value_counts().sort_index()
# 构造24小时数据（补全缺失小时）
hour_data = np.zeros(24)
for hour in range(24):
    hour_data[hour] = hour_counts.get(hour, 0)

# 转换为4x6矩阵（热力图格式）
hour_matrix = hour_data.reshape(4, 6)
plt.figure(figsize=(12, 8))
sns.heatmap(
    hour_matrix,
    annot=True,
    fmt='.0f',
    cmap='YlOrRd',
    xticklabels=[f'{6*i}-{6*i+5}' for i in range(6)],
    yticklabels=['0-5', '6-11', '12-17', '18-23']
)
plt.xlabel('时间段（小时）')
plt.ylabel('时间段（小时）')
plt.title('B站美食分区视频发布时间热力图')
plt.tight_layout()
plt.savefig('发布时间热力图.png', dpi=300, bbox_inches='tight')
plt.show()

# ====================== 3. 数据分析结论输出 ======================
print("=== B站美食分区视频数据分析结论 ===")
print(f"1. 视频平均播放量：{video_df['播放量'].mean():.0f}，中位数：{video_df['播放量'].median():.0f}")
print(f"2. 平均互动率：{video_df['互动率'].mean():.2%}，说明用户互动意愿{'较高' if video_df['互动率'].mean()>0.05 else '较低'}")
print(f"3. 评论情感分布：正面{emotion_counts['正面']/len(comment_df):.1%}，中性{emotion_counts['中性']/len(comment_df):.1%}，负面{emotion_counts['负面']/len(comment_df):.1%}")
print(f"4. 发布高峰时段：{hour_counts.idxmax()}点（共{hour_counts.max()}条视频）")