import jieba
from wordcloud import WordCloud, STOPWORDS
import calplot
import matplotlib as mpl
# 导入所需库
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import numpy as np
from matplotlib import font_manager
warnings.filterwarnings('ignore')

# ================= 1. 全局配置 =================
# 设置中文字体（修复中文显示问题）
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体，确保中文显示
plt.rcParams['axes.unicode_minus'] = False  # 显示负号
sns.set_style('whitegrid')
plt.rcParams['font.size'] = 12
plt.rcParams['axes.titleweight'] = 'bold'

# 定义字体属性
from matplotlib.font_manager import FontProperties
font = FontProperties(fname=r'C:\Windows\Fonts\simhei.ttf')

# ================= 2. 定义辅助函数 =================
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

# ================= 3. 加载并预处理数据 =================
# 替换为你的CSV文件路径
file_path = "BV1BK411L7DJ评论数据_1000条_清洗版.csv"
df = pd.read_csv(file_path, encoding='utf-8-sig')

# 说明：本脚本期望输入的 CSV 包含 `情感标签` 列（取值示例：正面/中性/负面），
# 该列通常在爬虫或预处理阶段通过情感分析得到（例如使用 SnowNLP 的 sentiments 得分并按阈值映射）。
# 如果输入数据没有该列，可在爬虫代码（如 `video_biibii_1.py` 的 `get_sentiment_label`）或单独预处理脚本中补充此列。

# 基础数据清洗
df = df[
    (df['评论长度'] > 0) & 
    (df['发布小时'] != -1) & 
    (df['点赞数'] >= 0)
].reset_index(drop=True)
df['发布小时'] = df['发布小时'].astype(int)
df_region = df[df['地区'] != '未知']

# 生成所有缺失的衍生字段（核心修复）
like_mean = df['点赞数'].mean()
df['点赞数是否高于均值'] = df['点赞数'].apply(lambda x: '是' if x > like_mean else '否')

len_median = df['评论长度'].median()
df['评论长度是否高于中位数'] = df['评论长度'].apply(lambda x: '是' if x > len_median else '否')

# 生成点赞数区间和评论长度区间（若CSV中无该字段）
if '点赞数区间' not in df.columns:
    df['点赞数区间'] = df['点赞数'].apply(get_like_range)
if '评论长度区间' not in df.columns:
    df['评论长度区间'] = df['评论长度'].apply(get_comment_len_range)

# 数据基础信息输出
print("=== 数据预处理完成 ===")
print(f"有效数据量：{len(df)} 条")
print(f"有效地区数据量：{len(df_region)} 条")
print(f"点赞数平均值：{like_mean:.1f}，评论长度中位数：{len_median:.1f}字")

# ================= 4. 一图一文件：7 张重要图 =================

# ================= 5. 14张图表生成 =================

# 1. 性别分布饼图
plt.figure(figsize=(6, 6))
gender_count = df['性别'].value_counts()
gender_labels = ['男', '女', '保密']
gender_colors = ['#A7C7E7', '#F7CAC9', '#B5EAD7']
explode = [0.1 if i == gender_count.values.argmax() else 0 for i in range(len(gender_count))]
plt.pie(gender_count.values, labels=gender_labels, autopct=lambda pct: f'{pct:.1f}%', colors=gender_colors, explode=explode, startangle=90, textprops={'fontproperties': font, 'fontsize': 14})
plt.title('1. 性别分布', fontsize=16, fontproperties=font)
plt.axis('equal')
plt.tight_layout()
plt.savefig('01_性别分布饼图.png', dpi=300)
plt.close()

# 2. 省份横向条形图Top10
plt.figure(figsize=(8, 6))
region_count = df_region['地区'].value_counts().head(10)
sns.barplot(y=region_count.index, x=region_count.values, palette='pastel')
plt.title('2. 省份分布Top10', fontsize=16, fontproperties=font)
plt.xlabel('评论数', fontproperties=font)
plt.ylabel('省份', fontproperties=font)
plt.yticks(fontproperties=font)
for i, v in enumerate(region_count.values):
    plt.text(v + 1, i, str(v), va='center', fontsize=12, fontproperties=font)
plt.tight_layout()
plt.savefig('02_省份Top10条形图.png', dpi=300)
plt.close()

# 3. 情感饼图（正面绿、中性灰、负面红）
plt.figure(figsize=(6, 6))
sentiment_count = df['情感标签'].value_counts()
sentiment_labels = ['正面', '中性', '负面']
sentiment_colors = ['#4CAF50', '#BDBDBD', '#F44336']
# 注：此处直接使用 `情感标签` 字段进行可视化，要求该字段已按统一命名与分类（正面/中性/负面）。
# 若分类标准不同，请先在数据框中统一映射后再绘图。
explode = [0.1 if i == sentiment_count.values.argmax() else 0 for i in range(len(sentiment_count))]
plt.pie([sentiment_count.get(l, 0) for l in sentiment_labels], labels=sentiment_labels, autopct=lambda pct: f'{pct:.1f}%', colors=sentiment_colors, explode=explode, startangle=90, textprops={'fontproperties': font, 'fontsize': 14})
plt.title('3. 情感分布', fontsize=16, fontproperties=font)
plt.axis('equal')
plt.tight_layout()
plt.savefig('03_情感分布饼图.png', dpi=300)
plt.close()

# 4. 24小时评论折线面积图
plt.figure(figsize=(10, 5))
hour_count = df.groupby('发布小时').size()
plt.fill_between(hour_count.index, hour_count.values, color='#90caf9', alpha=0.7)
plt.plot(hour_count.index, hour_count.values, marker='o', color='#1976d2')
plt.title('4. 24小时评论分布', fontsize=16, fontproperties=font)
plt.xlabel('小时（0-23）', fontproperties=font)
plt.ylabel('评论数', fontproperties=font)
plt.xticks(range(0, 24, 2), fontproperties=font)
plt.tight_layout()
plt.savefig('04_24小时评论折线面积图.png', dpi=300)
plt.close()

# 5. 评论长度直方图+KDE密度曲线
plt.figure(figsize=(8, 5))
sns.histplot(df['评论长度'], bins=20, kde=True, color='#81c784')
plt.title('5. 评论长度分布', fontsize=16, fontproperties=font)
plt.xlabel('评论长度', fontproperties=font)
plt.ylabel('频率', fontproperties=font)
plt.tight_layout()
plt.savefig('05_评论长度直方图_KDE.png', dpi=300)
plt.close()


# 6. 点赞数分箱柱状图（Y轴对数刻度）修正版
plt.figure(figsize=(8, 5))
# 保证最大值落入最后一个区间，且 bins 单调递增
like_max = int(df['点赞数'].max())
bins = [-1, 0, 10, 50, 100]
if like_max > 100:
    bins.append(like_max + 1)
labels = ['0', '1-10', '11-50', '51-100', '100+'] if like_max > 100 else ['0', '1-10', '11-50', '51-100']
like_bins = pd.cut(df['点赞数'], bins=bins, labels=labels, right=True)
like_bin_count = like_bins.value_counts().sort_index()
ax = sns.barplot(x=like_bin_count.index, y=like_bin_count.values, palette='Blues')
plt.yscale('log')
plt.title('6. 点赞数分箱分布', fontsize=16, fontproperties=font)
plt.xlabel('点赞数区间', fontproperties=font)
plt.ylabel('评论数（对数）', fontproperties=font)
for i, v in enumerate(like_bin_count.values):
    plt.text(i, v, str(v), ha='center', va='bottom', fontsize=11, fontproperties=font)
plt.tight_layout()
plt.savefig('06_点赞数分箱柱状图.png', dpi=300)
plt.close()

# 7. 每日评论日历热力图
if '发布日期' in df.columns:
    df['发布日期'] = pd.to_datetime(df['发布日期'])
    date_count = df.groupby('发布日期').size()
    fig, ax = calplot.calplot(date_count, cmap='YlGnBu', colorbar=True, suptitle='7. 每日评论日历热力图', suptitle_kws={'fontsize':16, 'fontproperties':font})
    plt.savefig('07_每日评论日历热力图.png', dpi=300)
    plt.close()


# 8. 星期×小时热度热力图（标注数值）修正
if '星期' in df.columns:
    pivot = df.pivot_table(index='星期', columns='发布小时', values='评论内容', aggfunc='count', fill_value=0)
    plt.figure(figsize=(12, 5))
    sns.heatmap(pivot, annot=True, fmt='d', cmap='YlOrRd')
    plt.title('8. 星期×小时评论热度', fontsize=16, fontproperties=font)
    plt.xlabel('小时', fontproperties=font)
    plt.ylabel('星期', fontproperties=font)
    plt.tight_layout()
    plt.savefig('08_星期小时热度热力图.png', dpi=300)
    plt.close()

# 9. 情感vs长度箱线图
plt.figure(figsize=(8, 5))
sns.boxplot(x='情感标签', y='评论长度', data=df, palette=sentiment_colors)
plt.title('9. 情感 vs 评论长度箱线图', fontsize=16, fontproperties=font)
plt.xlabel('情感标签', fontproperties=font)
plt.ylabel('评论长度', fontproperties=font)
plt.tight_layout()
plt.savefig('09_情感vs长度箱线图.png', dpi=300)
plt.close()

# 10. Top10省份情感堆叠柱状图
top10_region = df_region['地区'].value_counts().head(10).index
region_sent = df_region[df_region['地区'].isin(top10_region)].groupby(['地区', '情感标签']).size().unstack(fill_value=0)[sentiment_labels]
region_sent_pct = region_sent.div(region_sent.sum(axis=1), axis=0)
region_sent_pct.plot(kind='bar', stacked=True, color=sentiment_colors, figsize=(10, 6))
plt.title('10. Top10省份情感堆叠柱状图', fontsize=16, fontproperties=font)
plt.xlabel('省份', fontproperties=font)
plt.ylabel('占比', fontproperties=font)
plt.legend(title='情感', prop=font)
plt.xticks(rotation=45, fontproperties=font)  # 添加字体设置和旋转以显示中文省份名称
plt.tight_layout()
plt.savefig('10_Top10省份情感堆叠柱状图.png', dpi=300)
plt.close()

# 11. 长度vs点赞数散点图+拟合线（点赞取log1p）
plt.figure(figsize=(8, 5))
sample_df = df.sample(min(1000, len(df)))
sns.scatterplot(x='评论长度', y=np.log1p(sample_df['点赞数']), data=sample_df, alpha=0.6, color='#9966ff')
z = np.polyfit(sample_df['评论长度'], np.log1p(sample_df['点赞数']), 1)
p = np.poly1d(z)
plt.plot(sample_df['评论长度'], p(sample_df['评论长度']), 'r--', linewidth=1)
plt.title('11. 评论长度 vs 点赞数(log) 拟合', fontsize=16, fontproperties=font)
plt.xlabel('评论长度', fontproperties=font)
plt.ylabel('点赞数(log1p)', fontproperties=font)
plt.tight_layout()
plt.savefig('11_长度vs点赞数散点图拟合线.png', dpi=300)
plt.close()

# 12. 性别vs情感分组柱状图（显示比例）
gender_sent = df.groupby(['性别', '情感标签']).size().unstack(fill_value=0)[sentiment_labels]
gender_sent_pct = gender_sent.div(gender_sent.sum(axis=1), axis=0)
gender_sent_pct.plot(kind='bar', figsize=(8, 5), color=sentiment_colors)
plt.title('12. 性别 vs 情感分组柱状图', fontsize=16, fontproperties=font)
plt.xlabel('性别', fontproperties=font)
plt.ylabel('占比', fontproperties=font)
plt.legend(title='情感', prop=font)
plt.tight_layout()
plt.savefig('12_性别vs情感分组柱状图.png', dpi=300)
plt.close()

# 13. 词云图（jieba分词，去停用词）修正
text = ' '.join(df['评论内容'].astype(str))
words = jieba.lcut(text)
stopwords = set(STOPWORDS)
stopwords.update(['的', '了', '和', '是', '我', '也', '就', '都', '很', '在', '不', '有', '啊', '吗', '吧', '你', '这', '还', '一个', '人', '说', '没', '但', '呢', '！', '？', '…', '“', '”', '、', '（', '）', '～', '‘', '’', '：', '—', '～', '）', '（'])
filtered_words = [w for w in words if w not in stopwords and len(w) > 1]
wc = WordCloud(font_path=r'C:/Windows/Fonts/simhei.ttf', background_color='white', width=800, height=400, max_words=200, colormap='Pastel1').generate(' '.join(filtered_words))
plt.figure(figsize=(10, 5))
plt.imshow(wc, interpolation='bilinear')
plt.axis('off')
plt.title('13. 评论词云', fontsize=16, fontproperties=font)
plt.tight_layout()
plt.savefig('13_评论词云.png', dpi=300)
plt.close()

# 14. 数值字段相关性热力图（皮尔逊系数）
plt.figure(figsize=(7, 6))
num_cols = ['点赞数', '评论长度']
if '发布小时' in df.columns:
    num_cols.append('发布小时')
if '星期' in df.columns and df['星期'].dtype in [int, float]:
    num_cols.append('星期')
corr = df[num_cols].corr(method='pearson')
sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f', square=True, cbar=True, annot_kws={'size':13, 'fontproperties':font})
plt.title('14. 数值字段相关性热力图', fontsize=16, fontproperties=font)
plt.tight_layout()
plt.savefig('14_数值字段相关性热力图.png', dpi=300)
plt.close()

# 1. 评论者性别分布柱状图
plt.figure(figsize=(8, 5))
gender_count = df['性别'].value_counts()
gender_map = {'男': '男性', '女': '女性', '保密': '未知'}
gender_count.index = gender_count.index.map(gender_map)
ax = sns.barplot(x=gender_count.index, y=gender_count.values, palette='Set2')
plt.title('1. 评论者性别分布', fontsize=16, fontproperties=font)
plt.xlabel('性别', fontproperties=font)
plt.ylabel('评论数', fontproperties=font)
plt.xticks(fontproperties=font)
for i, v in enumerate(gender_count.values):
    plt.text(i, v + 2, str(v), ha='center', fontsize=11)
plt.tight_layout()
plt.savefig('01_评论者性别分布.png', dpi=300)
plt.close()

# 2. 评论情感标签分布饼图
plt.figure(figsize=(6, 6))
sentiment_count = df['情感标签'].value_counts()
colors = ['#66b3ff', '#ff9999', '#99ff99']
plt.pie(sentiment_count.values, labels=sentiment_count.index, autopct='%1.1f%%', colors=colors, startangle=90, textprops={'fontproperties': font})
plt.title('2. 评论情感标签分布', fontsize=16, fontproperties=font)
plt.tight_layout()
plt.savefig('02_评论情感标签分布.png', dpi=300)
plt.close()

# 3. 评论发布小时分布趋势折线图
plt.figure(figsize=(8, 5))
hour_count = df.groupby('发布小时').size()
sns.lineplot(x=hour_count.index, y=hour_count.values, marker='o', linewidth=2, color='#ff6666')
plt.title('3. 评论发布小时分布趋势', fontsize=16, fontproperties=font)
plt.xlabel('小时（0-23）', fontproperties=font)
plt.ylabel('评论数', fontproperties=font)
plt.xticks(range(0, 24, 2))
plt.grid(True, linestyle='--', alpha=0.4)
plt.tight_layout()
plt.savefig('03_评论发布小时分布趋势.png', dpi=300)
plt.close()

# 4. 评论长度分布直方图
plt.figure(figsize=(8, 5))
sns.histplot(df['评论长度'], bins=15, kde=True, color='#66cc99')
plt.title('4. 评论长度分布直方图', fontsize=16, fontproperties=font)
plt.xlabel('评论长度（字）', fontproperties=font)
plt.ylabel('频率', fontproperties=font)
plt.tight_layout()
plt.savefig('04_评论长度分布直方图.png', dpi=300)
plt.close()

# 5. 评论长度与点赞数相关性散点图
plt.figure(figsize=(8, 5))
sample_df = df.sample(min(1000, len(df)))
sns.scatterplot(x='评论长度', y='点赞数', data=sample_df, alpha=0.6, color='#9966ff')
z = np.polyfit(sample_df['评论长度'], sample_df['点赞数'], 1)
p = np.poly1d(z)
plt.plot(sample_df['评论长度'], p(sample_df['评论长度']), 'r--', linewidth=1)
plt.title('5. 评论长度与点赞数相关性', fontsize=16, fontproperties=font)
plt.xlabel('评论长度（字）', fontproperties=font)
plt.ylabel('点赞数', fontproperties=font)
plt.tight_layout()
plt.savefig('05_评论长度与点赞数相关性.png', dpi=300)
plt.close()

# 6. 不同情感标签的点赞数分布箱线图
plt.figure(figsize=(8, 5))
ax = sns.boxplot(x='情感标签', y='点赞数', data=df, palette='Set3')
plt.title('6. 不同情感标签的点赞数分布', fontsize=16, fontproperties=font)
plt.xlabel('情感标签', fontproperties=font)
plt.ylabel('点赞数', fontproperties=font)
plt.xticks(fontproperties=font)
plt.ylim(0, df['点赞数'].quantile(0.95))
plt.tight_layout()
plt.savefig('06_情感标签与点赞数箱线图.png', dpi=300)
plt.close()

# 7. 评论者地区分布（TOP10）柱状图
plt.figure(figsize=(8, 5))
region_count = df_region['地区'].value_counts().head(10)
ax = sns.barplot(x=region_count.values, y=region_count.index, palette='viridis')
plt.title('7. 评论者地区分布（TOP10）', fontsize=16, fontproperties=font)
plt.xlabel('评论数', fontproperties=font)
plt.ylabel('地区', fontproperties=font)
plt.yticks(fontproperties=font)
for i, v in enumerate(region_count.values):
    plt.text(v + 1, i, str(v), va='center', fontsize=10)
plt.tight_layout()
plt.savefig('07_评论者地区分布_TOP10.png', dpi=300)
plt.close()

print('✅ 7 张重要图已生成（1-7）。')

# ================= 8. 新增4张图表 =================

# 15. 性别与点赞数的箱线图
plt.figure(figsize=(8, 5))
sns.boxplot(x='性别', y='点赞数', data=df, palette='Set3')
plt.title('15. 性别与点赞数箱线图', fontsize=16, fontproperties=font)
plt.xlabel('性别', fontproperties=font)
plt.ylabel('点赞数', fontproperties=font)
plt.xticks(fontproperties=font)
plt.ylim(0, df['点赞数'].quantile(0.95))
plt.tight_layout()
plt.savefig('15_性别与点赞数箱线图.png', dpi=300)
plt.close()

# 16. 小时与情感的堆叠条形图
hour_sent = df.groupby(['发布小时', '情感标签']).size().unstack(fill_value=0)[sentiment_labels]
hour_sent_pct = hour_sent.div(hour_sent.sum(axis=1), axis=0)
hour_sent_pct.plot(kind='bar', stacked=True, color=sentiment_colors, figsize=(12, 6))
plt.title('16. 小时与情感堆叠条形图', fontsize=16, fontproperties=font)
plt.xlabel('小时', fontproperties=font)
plt.ylabel('占比', fontproperties=font)
plt.legend(title='情感', prop=font)
plt.xticks(rotation=0, fontproperties=font)
plt.tight_layout()
plt.savefig('16_小时与情感堆叠条形图.png', dpi=300)
plt.close()

# 17. 评论长度区间与情感的堆叠条形图
len_sent = df.groupby(['评论长度区间', '情感标签']).size().unstack(fill_value=0)[sentiment_labels]
len_sent_pct = len_sent.div(len_sent.sum(axis=1), axis=0)
len_sent_pct.plot(kind='bar', stacked=True, color=sentiment_colors, figsize=(10, 6))
plt.title('17. 评论长度区间与情感堆叠条形图', fontsize=16, fontproperties=font)
plt.xlabel('评论长度区间', fontproperties=font)
plt.ylabel('占比', fontproperties=font)
plt.legend(title='情感', prop=font)
plt.xticks(rotation=45, fontproperties=font)
plt.tight_layout()
plt.savefig('17_评论长度区间与情感堆叠条形图.png', dpi=300)
plt.close()

# 18. 地区Top10与平均点赞数的条形图
top10_region = df_region['地区'].value_counts().head(10).index
region_like_mean = df_region[df_region['地区'].isin(top10_region)].groupby('地区')['点赞数'].mean().sort_values(ascending=False)
plt.figure(figsize=(10, 6))
sns.barplot(x=region_like_mean.values, y=region_like_mean.index, palette='coolwarm')
plt.title('18. 地区Top10平均点赞数条形图', fontsize=16, fontproperties=font)
plt.xlabel('平均点赞数', fontproperties=font)
plt.ylabel('地区', fontproperties=font)
plt.yticks(fontproperties=font)
for i, v in enumerate(region_like_mean.values):
    plt.text(v + 0.01, i, f'{v:.1f}', va='center', fontsize=11, fontproperties=font)
plt.tight_layout()
plt.savefig('18_地区Top10平均点赞数条形图.png', dpi=300)
plt.close()

print('✅ 新增4张图表已生成（15-18）。')

# ================= 7. 核心分析结论输出 =================
print("\n" + "="*60)
print("=== 多维度核心分析结论 ===")
print("="*60)

# 1. 基础分布结论
gender_ratio = df['性别'].value_counts(normalize=True) * 100
sentiment_ratio = df['情感标签'].value_counts(normalize=True) * 100
peak_hour = df.groupby('发布小时').size().idxmax()

print(f"\n【基础分布结论】")
print(f"1. 性别分布：男性{gender_ratio.get('男', 0):.1f}%、女性{gender_ratio.get('女', 0):.1f}%、保密{gender_ratio.get('保密', 0):.1f}%")
print(f"2. 情感分布：中性{sentiment_ratio.get('中性', 0):.1f}%、正面{sentiment_ratio.get('正面', 0):.1f}%、负面{sentiment_ratio.get('负面', 0):.1f}%")
print(f"3. 活跃时段：{peak_hour}点（评论数{df.groupby('发布小时').size().max()}条）")

# 2. 相关性分析结论
corr = df[['点赞数', '评论长度']].corr().iloc[0,1]
print(f"\n【相关性分析结论】")
print(f"1. 评论长度与点赞数相关系数：{corr:.3f}")
if corr > 0.1:
    print(f"   → 结论：评论长度与点赞数呈弱正相关，更长的评论略易获得更多点赞")
elif corr < -0.1:
    print(f"   → 结论：评论长度与点赞数呈弱负相关，更短的评论略易获得更多点赞")
else:
    print(f"   → 结论：评论长度与点赞数几乎无相关性，点赞数由内容质量决定")

# 3. 交叉分析结论
cross_stats = pd.crosstab(df['情感标签'], df['性别'], normalize='index') * 100
print(f"\n【情感-性别交叉分析结论】")
for sentiment in ['正面', '中性', '负面']:
    if sentiment in cross_stats.index:
        max_gender = cross_stats.loc[sentiment].idxmax()
        max_ratio = cross_stats.loc[sentiment, max_gender]
        print(f"1. {sentiment}评论中，{max_gender}占比最高（{max_ratio:.1f}%）")

# 4. 点赞数分层结论
high_like_gender = df[df['点赞数是否高于均值']=='是']['性别'].value_counts(normalize=True) * 100
if len(high_like_gender) > 0:
    max_high_like = high_like_gender.idxmax()
    print(f"\n【高赞评论分析结论】")
    print(f"1. 高赞评论中，{max_high_like}占比{high_like_gender[max_high_like]:.1f}%")

# 5. 长度区间分析结论
len_like = df.groupby('评论长度区间')['点赞数'].mean().sort_values(ascending=False)
best_len_range = len_like.index[0]
best_len_mean = len_like.iloc[0]
print(f"\n【评论长度-点赞数分析结论】")
print(f"1. 平均点赞数最高的评论长度区间：{best_len_range}（{best_len_mean:.1f}赞）")

print("\n 所有可视化图表生成成功")