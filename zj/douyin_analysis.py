# ==============================================
# 基于Python的抖音用户数据分析与可视化
# 适配环境：Python 3.8+ / VS Code/IDEA
# 功能模块：数据生成→预处理→统计分析→可视化→洞察输出
# ==============================================

# 1. 导入所需库
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import warnings
from datetime import datetime, timedelta

# 忽略警告（提升输出整洁度）
warnings.filterwarnings('ignore')

# 设置中文字体（解决可视化中文乱码问题，关键！）
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False    # 解决负号显示问题

# 2. 构建模拟抖音用户数据集（贴近真实抖音用户行为特征）
def generate_douyin_data():
    """生成模拟抖音用户行为数据"""
    # 基础参数
    user_num = 1000  # 模拟1000个用户python douyin_analysis.py
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 3, 31)
    
    # 生成用户ID
    user_ids = [f'user_{i:04d}' for i in range(1, user_num+1)]
    
    # 生成用户基础属性
    genders = np.random.choice(['男', '女'], size=user_num, p=[0.48, 0.52])
    ages = np.random.choice(
        ['18-24', '25-30', '31-40', '41-50', '50+'], 
        size=user_num, 
        p=[0.35, 0.25, 0.2, 0.15, 0.05]
    )
    cities = np.random.choice(
        ['一线城市', '新一线城市', '二线城市', '三线及以下'],
        size=user_num,
        p=[0.15, 0.25, 0.3, 0.3]
    )
    
    # 生成用户行为数据（核心指标）
    watch_duration = np.random.normal(15, 5, user_num).clip(1, 60)  # 日均观看时长（分钟）
    like_num = np.random.poisson(20, user_num)  # 累计点赞数
    comment_num = np.random.poisson(5, user_num)  # 累计评论数
    share_num = np.random.poisson(3, user_num)  # 累计分享数
    follow_num = np.random.poisson(15, user_num)  # 关注博主数
    active_hour = np.random.choice(range(24), size=user_num, p=[
    0.01, 0.005, 0.005, 0.005, 0.01, 0.02, 0.05, 0.05,  # 0-8点 (和为0.155)
    0.04, 0.03, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08,     # 9-15点 (和为0.40)
    0.10, 0.09, 0.07, 0.06, 0.05, 0.03, 0.02, 0.025    # 16-23点 (和为0.445)
])
    
    # 构建DataFrame
    df = pd.DataFrame({
        'user_id': user_ids,
        'gender': genders,
        'age_group': ages,
        'city_level': cities,
        'avg_watch_duration': watch_duration.round(2),
        'total_likes': like_num,
        'total_comments': comment_num,
        'total_shares': share_num,
        'follow_count': follow_num,
        'active_hour': active_hour
    })
    
    # 添加日期维度（用户首次活跃日期）
    df['first_active_date'] = [
        start_date + timedelta(days=np.random.randint(0, (end_date-start_date).days))
        for _ in range(user_num)
    ]
    
    return df

# 3. 数据预处理函数
def preprocess_data(df):
    """数据预处理：缺失值、异常值处理"""
    # 1. 检查缺失值
    print("=== 缺失值统计 ===")
    print(df.isnull().sum())
    
    # 2. 处理异常值（例如观看时长为负的情况）
    df['avg_watch_duration'] = df['avg_watch_duration'].apply(lambda x: x if x>0 else 1)
    
    # 3. 数据类型转换
    df['first_active_date'] = pd.to_datetime(df['first_active_date'])
    df['active_time_period'] = df['active_hour'].apply(
        lambda x: '凌晨(0-6点)' if 0<=x<6 
        else '上午(6-12点)' if 6<=x<12
        else '下午(12-18点)' if 12<=x<18
        else '晚上(18-24点)'
    )
    
    # 4. 新增衍生指标（用户互动率）
    df['interaction_rate'] = (
        (df['total_likes'] + df['total_comments'] + df['total_shares']) 
        / df['avg_watch_duration']
    ).round(2)
    
    print("\n=== 数据预处理完成，数据基本信息 ===")
    print(df.info())
    print("\n=== 数据统计摘要 ===")
    print(df.describe())
    
    return df

# 4. 描述性统计分析
def descriptive_analysis(df):
    """用户数据描述性统计分析"""
    print("\n=====================================")
    print("          抖音用户数据统计分析         ")
    print("=====================================")
    
    # 4.1 基础属性分布
    print("\n1. 用户基础属性分布")
    print("--- 性别分布 ---")
    gender_dist = df['gender'].value_counts(normalize=True)*100
    print(gender_dist.round(2))
    
    print("\n--- 年龄分布 ---")
    age_dist = df['age_group'].value_counts(normalize=True)*100
    print(age_dist.round(2))
    
    print("\n--- 城市等级分布 ---")
    city_dist = df['city_level'].value_counts(normalize=True)*100
    print(city_dist.round(2))
    
    # 4.2 行为指标分析
    print("\n2. 用户行为核心指标")
    behavior_metrics = {
        '日均观看时长(分钟)': df['avg_watch_duration'].mean().round(2),
        '人均点赞数': df['total_likes'].mean().round(2),
        '人均评论数': df['total_comments'].mean().round(2),
        '人均分享数': df['total_shares'].mean().round(2),
        '平均互动率': df['interaction_rate'].mean().round(2)
    }
    for k, v in behavior_metrics.items():
        print(f"{k}: {v}")
    
    # 4.3 不同维度的行为差异
    print("\n3. 不同性别用户行为差异")
    gender_behavior = df.groupby('gender')[
        ['avg_watch_duration', 'total_likes', 'interaction_rate']
    ].mean().round(2)
    print(gender_behavior)
    
    print("\n4. 不同年龄段用户活跃时段分布")
    age_active = pd.crosstab(df['age_group'], df['active_time_period'], normalize='index')*100
    print(age_active.round(2))
    
    return {
        'gender_dist': gender_dist,
        'age_dist': age_dist,
        'city_dist': city_dist,
        'behavior_metrics': behavior_metrics,
        'gender_behavior': gender_behavior,
        'age_active': age_active
    }

# 5. 数据可视化（核心部分）
def data_visualization(df, stats_result):
    """生成论文可用的可视化图表"""
    # 设置图表风格和大小
    plt.style.use('seaborn-v0_8-whitegrid')
    fig = plt.figure(figsize=(20, 16))
    
    # 子图1：用户年龄分布（饼图）
    ax1 = plt.subplot(3, 3, 1)
    stats_result['age_dist'].plot(
        kind='pie', 
        autopct='%1.1f%%',
        ax=ax1,
        colors=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7'],
        explode=[0.05, 0.05, 0, 0, 0]
    )
    ax1.set_title('抖音用户年龄分布', fontsize=12, fontweight='bold')
    ax1.set_ylabel('')
    
    # 子图2：用户性别分布（柱状图）
    ax2 = plt.subplot(3, 3, 2)
    stats_result['gender_dist'].plot(
        kind='bar',
        ax=ax2,
        color=['#3498DB', '#E74C3C']
    )
    ax2.set_title('抖音用户性别分布', fontsize=12, fontweight='bold')
    ax2.set_ylabel('占比(%)')
    ax2.set_xlabel('性别')
    ax2.set_xticklabels(ax2.get_xticklabels(), rotation=0)
    
    # 子图3：不同城市等级用户观看时长对比
    ax3 = plt.subplot(3, 3, 3)
    sns.boxplot(x='city_level', y='avg_watch_duration', data=df, ax=ax3)
    ax3.set_title('不同城市等级用户日均观看时长', fontsize=12, fontweight='bold')
    ax3.set_xlabel('城市等级')
    ax3.set_ylabel('观看时长(分钟)')
    ax3.tick_params(axis='x', rotation=45)
    
    # 子图4：用户活跃时段分布
    ax4 = plt.subplot(3, 3, 4)
    df['active_hour'].value_counts().sort_index().plot(
        kind='line',
        ax=ax4,
        color='#E67E22',
        marker='o',
        linewidth=2
    )
    ax4.set_title('用户活跃时段分布', fontsize=12, fontweight='bold')
    ax4.set_xlabel('小时')
    ax4.set_ylabel('用户数')
    ax4.set_xlim(0, 23)
    
    # 子图5：点赞数vs观看时长相关性
    ax5 = plt.subplot(3, 3, 5)
    sns.scatterplot(
        x='avg_watch_duration', 
        y='total_likes', 
        hue='gender', 
        data=df,
        ax=ax5,
        alpha=0.6
    )
    ax5.set_title('观看时长与点赞数相关性', fontsize=12, fontweight='bold')
    ax5.set_xlabel('观看时长(分钟)')
    ax5.set_ylabel('点赞数')
    
    # 子图6：不同年龄段互动率对比
    ax6 = plt.subplot(3, 3, 6)
    age_interaction = df.groupby('age_group')['interaction_rate'].mean().sort_values(ascending=False)
    age_interaction.plot(
        kind='barh',
        ax=ax6,
        color='#9B59B6'
    )
    ax6.set_title('不同年龄段用户互动率', fontsize=12, fontweight='bold')
    ax6.set_xlabel('互动率')
    ax6.set_ylabel('年龄段')
    
    # 子图7：关注数分布（直方图）
    ax7 = plt.subplot(3, 3, 7)
    df['follow_count'].plot(
        kind='hist',
        ax=ax7,
        bins=20,
        color='#1ABC9C',
        edgecolor='black'
    )
    ax7.set_title('用户关注博主数量分布', fontsize=12, fontweight='bold')
    ax7.set_xlabel('关注数')
    ax7.set_ylabel('用户数')
    
    # 子图8：不同性别用户行为指标对比
    ax8 = plt.subplot(3, 3, 8)
    stats_result['gender_behavior'][['avg_watch_duration', 'total_likes']].plot(
        kind='bar',
        ax=ax8,
        width=0.8
    )
    ax8.set_title('不同性别用户核心行为指标', fontsize=12, fontweight='bold')
    ax8.set_xlabel('性别')
    ax8.set_ylabel('数值')
    ax8.set_xticklabels(ax8.get_xticklabels(), rotation=0)
    ax8.legend()
    
    # 子图9：用户活跃时段分布（时段维度）
    ax9 = plt.subplot(3, 3, 9)
    df['active_time_period'].value_counts().plot(
        kind='pie',
        autopct='%1.1f%%',
        ax=ax9,
        colors=['#FF9FF3', '#54A0FF', '#5F27CD', '#00D2D3']
    )
    ax9.set_title('用户活跃时段分布（时段维度）', fontsize=12, fontweight='bold')
    ax9.set_ylabel('')
    
    # 调整布局并保存
    plt.tight_layout()
    plt.savefig('douyin_user_analysis_visualization.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # 生成交互式可视化（可选，提升论文档次）
    fig_interactive = px.scatter(
        df,
        x='avg_watch_duration',
        y='interaction_rate',
        color='age_group',
        size='total_likes',
        hover_data=['user_id', 'city_level'],
        title='抖音用户观看时长与互动率关系（交互式）'
    )
    fig_interactive.write_html('douyin_interactive_visualization.html')
    print("✅ 交互式可视化已保存为HTML文件")

# 6. 主函数（执行流程）
def main():
    """主执行函数"""
    print("===== 抖音用户数据分析与可视化开始 =====")
    
    # 步骤1：生成/加载数据
    print("\n[1/4] 生成模拟用户数据...")
    df = generate_douyin_data()
    
    # 步骤2：数据预处理
    print("\n[2/4] 数据预处理...")
    df_processed = preprocess_data(df)
    
    # 步骤3：描述性统计分析
    print("\n[3/4] 执行统计分析...")
    stats_result = descriptive_analysis(df_processed)
    
    # 步骤4：数据可视化
    print("\n[4/4] 生成可视化图表...")
    data_visualization(df_processed, stats_result)
    
    # 保存处理后的数据（便于后续分析）
    df_processed.to_csv('douyin_user_data_processed.csv', index=False, encoding='utf-8-sig')
    print("\n✅ 处理后的数据已保存为CSV文件")
    print("\n===== 抖音用户数据分析与可视化完成 =====")

# 执行主函数
if __name__ == '__main__':
    main()